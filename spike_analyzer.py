"""
Spike Analysis Suite for Backyard Brains Spike Recorder Recordings
Analyzes extracellular spike recordings for:
- Event detection
- RMS calculation
- Waveform classification (biphasic vs triphasic)
- Comparison across conditions and groups
"""

import numpy as np
import pandas as pd
from scipy import signal
from scipy.signal import find_peaks
from pathlib import Path
import json
from dataclasses import dataclass, asdict
from typing import List, Dict, Tuple, Optional
import warnings

warnings.filterwarnings('ignore')


@dataclass
class SpikeMetrics:
    """Container for spike metrics from a single recording"""
    filename: str
    condition: str
    group_id: str
    sampling_rate: float
    duration_seconds: float
    spike_count: int
    firing_rate: float
    rms_voltage: float
    mean_amplitude: float
    biphasic_count: int
    triphasic_count: int
    other_count: int
    biphasic_ratio: float
    triphasic_ratio: float
    mean_waveform_duration_ms: float
    

class SpikeRecorder:
    """Reads and parses Backyard Brains Spike Recorder CSV files"""
    
    def __init__(self, filepath: str):
        self.filepath = Path(filepath)
        self.data = None
        self.metadata = {}
        self.sampling_rate = None
        
    def load(self) -> Tuple[np.ndarray, float]:
        """
        Load spike recorder CSV file
        Returns: (signal array, sampling_rate)
        """
        with open(self.filepath, 'r') as f:
            lines = f.readlines()
        
        # Parse header
        header_lines = 0
        for i, line in enumerate(lines):
            if line.startswith('#'):
                header_lines = i + 1
                # Extract metadata
                if 'Sample Rate' in line or 'sample rate' in line.lower():
                    self.sampling_rate = float(line.split(':')[1].strip())
                if 'Date' in line or 'date' in line.lower():
                    self.metadata['date'] = line.split(':')[1].strip()
            else:
                break
        
        # If no sampling rate found in header, try common default
        if self.sampling_rate is None:
            self.sampling_rate = 10000  # Backyard Brains default
        
        # Read data
        df = pd.read_csv(self.filepath, skiprows=header_lines)
        
        # Handle different column naming conventions
        signal_col = None
        for col in df.columns:
            if 'channel' in col.lower() or 'voltage' in col.lower() or 'signal' in col.lower():
                signal_col = col
                break
        
        if signal_col is None:
            # Assume first numeric column after time
            signal_col = df.columns[-1]
        
        self.data = df[signal_col].values.astype(float)
        return self.data, self.sampling_rate


class SpikeDetector:
    """Detects spikes in filtered neural signal"""
    
    def __init__(self, signal: np.ndarray, sampling_rate: float, 
                 threshold_std: float = 5.0, min_peak_distance_ms: float = 2.0):
        """
        Args:
            signal: raw voltage trace
            sampling_rate: in Hz
            threshold_std: spike threshold in standard deviations of noise
            min_peak_distance_ms: minimum distance between peaks in milliseconds
        """
        self.signal = signal
        self.sampling_rate = sampling_rate
        self.threshold_std = threshold_std
        self.min_peak_distance_ms = min_peak_distance_ms
        
    def filter_signal(self) -> np.ndarray:
        """Apply bandpass filter (300-5000 Hz) to isolate spikes"""
        nyquist = self.sampling_rate / 2
        low_cutoff = 300 / nyquist
        high_cutoff = 5000 / nyquist
        
        # Ensure cutoff frequencies are valid
        low_cutoff = max(0.001, min(low_cutoff, 0.99))
        high_cutoff = max(0.001, min(high_cutoff, 0.99))
        
        if low_cutoff >= high_cutoff:
            high_cutoff = min(0.99, low_cutoff + 0.1)
        
        b, a = signal.butter(4, [low_cutoff, high_cutoff], btype='band')
        return signal.filtfilt(b, a, self.signal)
    
    def detect_spikes(self) -> np.ndarray:
        """
        Detect spike times using threshold crossing
        Returns: array of spike indices
        """
        filtered = self.filter_signal()
        
        # Calculate adaptive threshold
        noise_std = np.std(filtered)
        threshold = -self.threshold_std * noise_std
        
        # Find negative peaks
        min_distance = int((self.min_peak_distance_ms / 1000) * self.sampling_rate)
        spike_indices, _ = find_peaks(-filtered, height=threshold, distance=min_distance)
        
        return spike_indices
    
    def calculate_rms(self) -> float:
        """Calculate RMS voltage of the signal"""
        return np.sqrt(np.mean(self.signal ** 2))


class WaveformAnalyzer:
    """Extracts and analyzes spike waveforms"""
    
    def __init__(self, signal: np.ndarray, spike_indices: np.ndarray, 
                 sampling_rate: float, window_ms: float = 3.0):
        """
        Args:
            signal: raw voltage trace
            spike_indices: indices of detected spikes
            sampling_rate: in Hz
            window_ms: window duration around spike in milliseconds
        """
        self.signal = signal
        self.spike_indices = spike_indices
        self.sampling_rate = sampling_rate
        self.window_ms = window_ms
        self.window_samples = int((window_ms / 1000) * sampling_rate)
        
    def extract_waveforms(self) -> np.ndarray:
        """
        Extract waveforms around each spike
        Returns: (n_spikes, window_samples*2) array
        """
        waveforms = []
        for spike_idx in self.spike_indices:
            start = spike_idx - self.window_samples
            end = spike_idx + self.window_samples
            
            if start >= 0 and end < len(self.signal):
                waveforms.append(self.signal[start:end])
        
        return np.array(waveforms)
    
    def classify_waveform(self, waveform: np.ndarray) -> str:
        """
        Classify waveform as biphasic, triphasic, or other
        Based on number of peaks and troughs
        """
        # Find peaks and troughs
        peaks, _ = find_peaks(waveform, distance=len(waveform)//10)
        troughs, _ = find_peaks(-waveform, distance=len(waveform)//10)
        
        num_peaks = len(peaks)
        num_troughs = len(troughs)
        total_extrema = num_peaks + num_troughs
        
        # Biphasic: 2 extrema (1 peak, 1 trough in any order)
        if total_extrema == 2:
            return 'biphasic'
        # Triphasic: 3 extrema (2 peaks + 1 trough or 1 peak + 2 troughs)
        elif total_extrema == 3:
            return 'triphasic'
        else:
            return 'other'
    
    def classify_all_waveforms(self, waveforms: np.ndarray) -> List[str]:
        """Classify all waveforms"""
        return [self.classify_waveform(wf) for wf in waveforms]
    
    def get_mean_amplitude(self, waveforms: np.ndarray) -> float:
        """Calculate mean peak-to-peak amplitude"""
        amplitudes = [np.ptp(wf) for wf in waveforms]
        return np.mean(amplitudes) if amplitudes else 0.0
    
    def get_mean_waveform_duration(self, waveforms: np.ndarray) -> float:
        """Estimate mean waveform duration in milliseconds"""
        if len(waveforms) == 0:
            return 0.0
        # Use full window duration as estimate
        return self.window_ms * 2


class RecordingAnalyzer:
    """Main analyzer for a single recording"""
    
    def __init__(self, filepath: str, condition: str = "unknown", 
                 group_id: str = "unknown"):
        self.filepath = filepath
        self.condition = condition
        self.group_id = group_id
        self.metrics = None
        
    def analyze(self, threshold_std: float = 5.0) -> SpikeMetrics:
        """
        Full analysis pipeline for a recording
        Returns: SpikeMetrics object
        """
        # Load data
        recorder = SpikeRecorder(self.filepath)
        signal_data, sr = recorder.load()
        
        # Detect spikes
        detector = SpikeDetector(signal_data, sr, threshold_std=threshold_std)
        spike_indices = detector.detect_spikes()
        rms = detector.calculate_rms()
        
        # Extract and classify waveforms
        analyzer = WaveformAnalyzer(signal_data, spike_indices, sr)
        waveforms = analyzer.extract_waveforms()
        
        if len(waveforms) > 0:
            classifications = analyzer.classify_all_waveforms(waveforms)
            biphasic_count = classifications.count('biphasic')
            triphasic_count = classifications.count('triphasic')
            other_count = classifications.count('other')
            mean_amplitude = analyzer.get_mean_amplitude(waveforms)
            mean_duration = analyzer.get_mean_waveform_duration(waveforms)
        else:
            biphasic_count = triphasic_count = other_count = 0
            mean_amplitude = mean_duration = 0.0
        
        # Calculate metrics
        total_spikes = len(spike_indices)
        duration_seconds = len(signal_data) / sr
        firing_rate = total_spikes / duration_seconds if duration_seconds > 0 else 0
        
        total_classified = biphasic_count + triphasic_count + other_count
        biphasic_ratio = biphasic_count / total_classified if total_classified > 0 else 0
        triphasic_ratio = triphasic_count / total_classified if total_classified > 0 else 0
        
        self.metrics = SpikeMetrics(
            filename=Path(self.filepath).name,
            condition=self.condition,
            group_id=self.group_id,
            sampling_rate=sr,
            duration_seconds=duration_seconds,
            spike_count=total_spikes,
            firing_rate=firing_rate,
            rms_voltage=rms,
            mean_amplitude=mean_amplitude,
            biphasic_count=biphasic_count,
            triphasic_count=triphasic_count,
            other_count=other_count,
            biphasic_ratio=biphasic_ratio,
            triphasic_ratio=triphasic_ratio,
            mean_waveform_duration_ms=mean_duration
        )
        
        return self.metrics


class RecordingComparator:
    """Compare metrics across multiple recordings"""
    
    def __init__(self):
        self.all_metrics = []
        
    def add_analysis(self, metrics: SpikeMetrics):
        """Add a recording's metrics to the comparison"""
        self.all_metrics.append(metrics)
    
    def get_dataframe(self) -> pd.DataFrame:
        """Get all metrics as a pandas DataFrame"""
        data = [asdict(m) for m in self.all_metrics]
        return pd.DataFrame(data)
    
    def compare_conditions(self) -> Dict:
        """Compare metrics grouped by condition"""
        df = self.get_dataframe()
        
        comparison = {}
        for condition in df['condition'].unique():
            condition_data = df[df['condition'] == condition]
            comparison[condition] = {
                'n_recordings': len(condition_data),
                'mean_firing_rate': condition_data['firing_rate'].mean(),
                'std_firing_rate': condition_data['firing_rate'].std(),
                'mean_rms': condition_data['rms_voltage'].mean(),
                'std_rms': condition_data['rms_voltage'].std(),
                'mean_biphasic_ratio': condition_data['biphasic_ratio'].mean(),
                'mean_triphasic_ratio': condition_data['triphasic_ratio'].mean(),
                'mean_spike_count': condition_data['spike_count'].mean(),
            }
        
        return comparison
    
    def compare_groups(self) -> Dict:
        """Compare metrics grouped by experimental group"""
        df = self.get_dataframe()
        
        comparison = {}
        for group in df['group_id'].unique():
            group_data = df[df['group_id'] == group]
            comparison[group] = {
                'n_recordings': len(group_data),
                'mean_firing_rate': group_data['firing_rate'].mean(),
                'std_firing_rate': group_data['firing_rate'].std(),
                'mean_rms': group_data['rms_voltage'].mean(),
                'std_rms': group_data['rms_voltage'].std(),
                'mean_biphasic_ratio': group_data['biphasic_ratio'].mean(),
                'mean_triphasic_ratio': group_data['triphasic_ratio'].mean(),
            }
        
        return comparison
    
    def compare_condition_and_group(self) -> Dict:
        """Compare metrics grouped by both condition and group"""
        df = self.get_dataframe()
        
        comparison = {}
        for condition in df['condition'].unique():
            comparison[condition] = {}
            condition_data = df[df['condition'] == condition]
            
            for group in condition_data['group_id'].unique():
                subset = condition_data[condition_data['group_id'] == group]
                comparison[condition][group] = {
                    'n_recordings': len(subset),
                    'mean_firing_rate': subset['firing_rate'].mean(),
                    'std_firing_rate': subset['firing_rate'].std(),
                    'mean_rms': subset['rms_voltage'].mean(),
                    'std_rms': subset['rms_voltage'].std(),
                    'mean_biphasic_ratio': subset['biphasic_ratio'].mean(),
                    'mean_triphasic_ratio': subset['triphasic_ratio'].mean(),
                    'recordings': subset['filename'].tolist(),
                }
        
        return comparison
    
    def save_report(self, output_path: str):
        """Save detailed comparison report to file"""
        df = self.get_dataframe()
        
        report = {
            'summary_by_condition': self.compare_conditions(),
            'summary_by_group': self.compare_groups(),
            'summary_by_condition_and_group': self.compare_condition_and_group(),
            'all_recordings': [asdict(m) for m in self.all_metrics]
        }
        
        with open(output_path, 'w') as f:
            json.dump(report, f, indent=2, default=str)
        
        print(f"Report saved to {output_path}")
        
        # Also save as CSV for easy viewing
        csv_path = output_path.replace('.json', '.csv')
        df.to_csv(csv_path, index=False)
        print(f"CSV report saved to {csv_path}")


def batch_analyze_recordings(recording_paths: List[str], 
                             conditions: List[str],
                             group_ids: List[str]) -> RecordingComparator:
    """
    Batch analyze multiple recordings
    
    Args:
        recording_paths: list of file paths
        conditions: list of condition labels (same length as recording_paths)
        group_ids: list of group IDs (same length as recording_paths)
    
    Returns:
        RecordingComparator object with all analyses
    """
    comparator = RecordingComparator()
    
    for filepath, condition, group_id in zip(recording_paths, conditions, group_ids):
        print(f"Analyzing {Path(filepath).name} ({condition}, {group_id})...")
        
        analyzer = RecordingAnalyzer(filepath, condition, group_id)
        metrics = analyzer.analyze()
        comparator.add_analysis(metrics)
        
        print(f"  - {metrics.spike_count} spikes detected")
        print(f"  - Firing rate: {metrics.firing_rate:.2f} Hz")
        print(f"  - Biphasic: {metrics.biphasic_ratio*100:.1f}%, "
              f"Triphasic: {metrics.triphasic_ratio*100:.1f}%")
    
    return comparator


if __name__ == "__main__":
    # Example usage
    print("Spike Analysis Suite - Example Usage")
    print("=" * 50)
    
    # Example: Single file analysis
    # analyzer = RecordingAnalyzer("path/to/recording.csv", 
    #                              condition="control", 
    #                              group_id="group_1")
    # metrics = analyzer.analyze()
    # print(metrics)
    
    # Example: Batch analysis with comparison
    # recording_files = [
    #     "recordings/control_1.csv",
    #     "recordings/control_2.csv",
    #     "recordings/treatment_1.csv",
    #     "recordings/treatment_2.csv",
    # ]
    # conditions = ["control", "control", "treatment", "treatment"]
    # groups = ["group_A", "group_A", "group_A", "group_B"]
    
    # comparator = batch_analyze_recordings(recording_files, conditions, groups)
    # comparator.save_report("analysis_results.json")
    
    print("\nTo analyze your recordings:")
    print("1. Import the module: from spike_analyzer import *")
    print("2. For single file: analyzer = RecordingAnalyzer('path.csv', 'condition', 'group')")
    print("3. For batch: use batch_analyze_recordings(files, conditions, groups)")
