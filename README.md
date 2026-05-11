# Spike Analysis Suite

Comprehensive Python toolkit for analyzing extracellular spike recordings from **Backyard Brains Spike Recorder** app.

## Features

✅ **Spike Detection** - Automated detection of action potentials using adaptive thresholding  
✅ **RMS Calculation** - Signal quality metrics  
✅ **Waveform Classification** - Automatic biphasic/triphasic detection  
✅ **Event Analysis** - Extract and analyze spike waveforms  
✅ **Cross-Recording Comparison** - Compare any number of recordings  
✅ **Condition Pooling** - Combine recordings by experimental condition  
✅ **Group Analysis** - Pool same-condition data across different subjects  
✅ **Batch Export** - JSON reports + CSV spreadsheets  

## Installation

```bash
git clone https://github.com/harshkhorwal28-hash/spike-analysis.git
cd spike-analysis
pip install -r requirements.txt
```

## Quick Start

### Analyze a Single Recording

```python
from spike_analyzer import RecordingAnalyzer

analyzer = RecordingAnalyzer(
    "path/to/recording.csv",
    condition="control",
    group_id="subject_001"
)

metrics = analyzer.analyze()
print(f"Spike count: {metrics.spike_count}")
print(f"Firing rate: {metrics.firing_rate:.2f} Hz")
print(f"Biphasic ratio: {metrics.biphasic_ratio*100:.1f}%")
print(f"Triphasic ratio: {metrics.triphasic_ratio*100:.1f}%")
```

### Batch Analysis with Comparison

```python
from spike_analyzer import batch_analyze_recordings

recording_files = [
    "control_1.csv",
    "control_2.csv",
    "treatment_1.csv",
    "treatment_2.csv",
]

conditions = ["control", "control", "treatment", "treatment"]
groups = ["mouse_A", "mouse_B", "mouse_A", "mouse_B"]

comparator = batch_analyze_recordings(recording_files, conditions, groups)

# Get results as DataFrame
df = comparator.get_dataframe()
print(df)

# Compare conditions
summary = comparator.compare_conditions()
for condition, stats in summary.items():
    print(f"\n{condition}:")
    print(f"  Firing rate: {stats['mean_firing_rate']:.2f} ± {stats['std_firing_rate']:.2f} Hz")
    print(f"  RMS: {stats['mean_rms']:.2f} ± {stats['std_rms']:.2f} µV")
    print(f"  Biphasic: {stats['mean_biphasic_ratio']*100:.1f}%")
    print(f"  Triphasic: {stats['mean_triphasic_ratio']*100:.1f}%")

# Save detailed report
comparator.save_report("results.json")
```

## Output Metrics

For each recording, you get:

| Metric | Description |
|--------|-------------|
| `spike_count` | Total number of detected spikes |
| `firing_rate` | Spikes per second (Hz) |
| `rms_voltage` | RMS voltage of the signal |
| `mean_amplitude` | Mean peak-to-peak waveform amplitude |
| `biphasic_count` | Number of biphasic spikes |
| `triphasic_count` | Number of triphasic spikes |
| `other_count` | Number of unclassified spikes |
| `biphasic_ratio` | Proportion of biphasic spikes (0-1) |
| `triphasic_ratio` | Proportion of triphasic spikes (0-1) |
| `duration_seconds` | Recording duration |

## Supported File Formats

### Backyard Brains Spike Recorder CSV Format

```
# Backyard Brains Recording
# Date: 2024-06-12 14:32:00
# Sample Rate: 10000
# Channels: 1

Time,Channel 1
0.00000,512
0.00010,530
0.00020,545
...
```

The script automatically:
- Parses headers to extract sampling rate
- Detects column names (Channel, Voltage, Signal)
- Handles missing time columns

## API Reference

### RecordingAnalyzer

Analyze a single recording file.

```python
RecordingAnalyzer(filepath, condition="unknown", group_id="unknown")
```

**Parameters:**
- `filepath` (str): Path to CSV recording file
- `condition` (str): Experimental condition label
- `group_id` (str): Subject/group identifier

**Methods:**
- `analyze(threshold_std=5.0)`: Run full analysis pipeline
  - Returns: `SpikeMetrics` object

### RecordingComparator

Compare metrics across multiple recordings.

```python
comparator = RecordingComparator()
```

**Methods:**
- `add_analysis(metrics)`: Add a recording's metrics
- `get_dataframe()`: Get all metrics as pandas DataFrame
- `compare_conditions()`: Get summary statistics by condition
- `compare_groups()`: Get summary statistics by group
- `compare_condition_and_group()`: Get summary by condition × group
- `save_report(output_path)`: Save JSON and CSV reports

### batch_analyze_recordings

Convenience function for batch analysis.

```python
batch_analyze_recordings(recording_paths, conditions, group_ids)
```

**Parameters:**
- `recording_paths` (list): File paths to analyze
- `conditions` (list): Condition labels for each file
- `group_ids` (list): Group/subject IDs for each file

**Returns:**
- `RecordingComparator` object with all analyses

## Examples

See `examples.py` for:
1. Single recording analysis
2. Batch analysis (same condition)
3. Compare two conditions
4. Multiple subjects × multiple conditions
5. Working with results DataFrame

## Algorithm Details

### Spike Detection
1. Apply 4th-order Butterworth bandpass filter (300-5000 Hz)
2. Calculate noise standard deviation
3. Use adaptive threshold (default: -5 × noise std)
4. Detect negative peaks with minimum peak distance (2 ms)

### Waveform Classification
1. Extract waveforms around detected spikes (±3 ms window)
2. Find peaks and troughs in each waveform
3. Classify based on extrema count:
   - **Biphasic**: 2 extrema (1 peak + 1 trough)
   - **Triphasic**: 3 extrema (2 peaks + 1 trough or vice versa)
   - **Other**: All other patterns

### RMS Calculation
- Calculated on raw, unfiltered signal
- Formula: √(mean(signal²))

## Customization

### Adjust Detection Parameters

```python
from spike_analyzer import RecordingAnalyzer

analyzer = RecordingAnalyzer("recording.csv", "control", "group_1")
metrics = analyzer.analyze(threshold_std=3.0)  # More sensitive
# or
metrics = analyzer.analyze(threshold_std=7.0)  # Less sensitive
```

### Adjust Waveform Window

```python
from spike_analyzer import WaveformAnalyzer

analyzer = WaveformAnalyzer(
    signal_data, 
    spike_indices, 
    sampling_rate,
    window_ms=5.0  # Larger window
)
```

## Troubleshooting

**No spikes detected:**
- Check file format and column names
- Lower `threshold_std` parameter
- Verify signal quality (high noise can prevent detection)

**Unusual waveform classifications:**
- Check that extracted waveforms have correct alignment
- Adjust `window_ms` parameter
- Inspect raw waveforms using visualization tools

**Memory issues with large files:**
- Process files in batches
- Use `RecordingComparator` incrementally

## Citation

If you use this tool in research, please cite:

```bibtex
@software{spike_analysis_2024,
  title={Spike Analysis Suite},
  author={Your Name},
  year={2024},
  url={https://github.com/harshkhorwal28-hash/spike-analysis}
}
```

## License

MIT License - See LICENSE file for details

## Contributing

Contributions welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Submit a pull request

## Support

For issues, questions, or suggestions:
- Open an issue on GitHub
- Check existing examples in `examples.py`
- Review `quick_reference.py` for common tasks

## Acknowledgments

- [Backyard Brains](https://backyardbrains.com/) for hardware and data format
- SciPy and NumPy communities
