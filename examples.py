"""
Example usage scripts for the Spike Analysis Suite
"""

from spike_analyzer import (
    RecordingAnalyzer, 
    RecordingComparator, 
    batch_analyze_recordings,
    SpikeRecorder
)
from pathlib import Path
import pandas as pd


def example_1_single_recording():
    """Analyze a single recording file"""
    print("=" * 60)
    print("EXAMPLE 1: Single Recording Analysis")
    print("=" * 60)
    
    # Replace with your actual file path
    filepath = "path/to/your/recording.csv"
    
    # Create analyzer with condition and group labels
    analyzer = RecordingAnalyzer(
        filepath, 
        condition="control",  # Label for experimental condition
        group_id="subject_001"  # Label for subject/group
    )
    
    # Run analysis
    metrics = analyzer.analyze(threshold_std=5.0)
    
    # Print results
    print(f"\nFile: {metrics.filename}")
    print(f"Duration: {metrics.duration_seconds:.2f} seconds")
    print(f"Spike count: {metrics.spike_count}")
    print(f"Firing rate: {metrics.firing_rate:.2f} Hz")
    print(f"RMS voltage: {metrics.rms_voltage:.2f} µV")
    print(f"Mean amplitude: {metrics.mean_amplitude:.2f} µV")
    print(f"\nWaveform classification:")
    print(f"  Biphasic: {metrics.biphasic_count} ({metrics.biphasic_ratio*100:.1f}%)")
    print(f"  Triphasic: {metrics.triphasic_count} ({metrics.triphasic_ratio*100:.1f}%)")
    print(f"  Other: {metrics.other_count}")


def example_2_batch_analysis_same_condition():
    """Analyze multiple recordings from the same condition"""
    print("\n" + "=" * 60)
    print("EXAMPLE 2: Batch Analysis - Same Condition")
    print("=" * 60)
    
    # List your recording files
    recording_files = [
        "path/to/control_animal_1.csv",
        "path/to/control_animal_2.csv",
        "path/to/control_animal_3.csv",
    ]
    
    # Labels for each recording
    conditions = ["control"] * len(recording_files)
    group_ids = ["subject_001", "subject_002", "subject_003"]
    
    # Batch analyze
    comparator = batch_analyze_recordings(recording_files, conditions, group_ids)
    
    # Get results as DataFrame
    df = comparator.get_dataframe()
    print("\n" + df.to_string(index=False))
    
    # Get summary by condition
    summary = comparator.compare_conditions()
    print("\n\nSummary by Condition:")
    for condition, stats in summary.items():
        print(f"\n{condition}:")
        print(f"  N recordings: {stats['n_recordings']}")
        print(f"  Mean firing rate: {stats['mean_firing_rate']:.2f} ± {stats['std_firing_rate']:.2f} Hz")
        print(f"  Mean RMS: {stats['mean_rms']:.2f} ± {stats['std_rms']:.2f} µV")
        print(f"  Mean biphasic ratio: {stats['mean_biphasic_ratio']*100:.1f}%")
        print(f"  Mean triphasic ratio: {stats['mean_triphasic_ratio']*100:.1f}%")


def example_3_compare_conditions():
    """Compare two conditions (e.g., control vs treatment)"""
    print("\n" + "=" * 60)
    print("EXAMPLE 3: Compare Conditions (Control vs Treatment)")
    print("=" * 60)
    
    recording_files = [
        "path/to/control_1.csv",
        "path/to/control_2.csv",
        "path/to/control_3.csv",
        "path/to/treatment_1.csv",
        "path/to/treatment_2.csv",
        "path/to/treatment_3.csv",
    ]
    
    conditions = ["control", "control", "control", "treatment", "treatment", "treatment"]
    group_ids = ["S001", "S002", "S003", "S001", "S002", "S003"]
    
    # Batch analyze
    comparator = batch_analyze_recordings(recording_files, conditions, group_ids)
    
    # Compare conditions
    condition_comparison = comparator.compare_conditions()
    
    print("\n\nCondition Comparison:")
    print("-" * 60)
    for condition in sorted(condition_comparison.keys()):
        stats = condition_comparison[condition]
        print(f"\n{condition.upper()}:")
        print(f"  Recordings analyzed: {stats['n_recordings']}")
        print(f"  Firing rate: {stats['mean_firing_rate']:.2f} ± {stats['std_firing_rate']:.2f} Hz")
        print(f"  RMS voltage: {stats['mean_rms']:.2f} ± {stats['std_rms']:.2f} µV")
        print(f"  Amplitude: {stats['mean_rms']:.2f} µV")
        print(f"  Biphasic: {stats['mean_biphasic_ratio']*100:.1f}%")
        print(f"  Triphasic: {stats['mean_triphasic_ratio']*100:.1f}%")
        print(f"  Total spikes: {stats['mean_spike_count']:.0f} per recording")
    
    # Save detailed report
    comparator.save_report("comparison_results.json")


def example_4_multiple_subjects_and_conditions():
    """Compare conditions across multiple subjects/groups"""
    print("\n" + "=" * 60)
    print("EXAMPLE 4: Multiple Subjects × Multiple Conditions")
    print("=" * 60)
    
    # Simulate a 2×3 design: 2 conditions, 3 subjects
    recording_files = [
        # Control condition - 3 subjects
        "recordings/subject_A_control.csv",
        "recordings/subject_B_control.csv",
        "recordings/subject_C_control.csv",
        # Treatment condition - same 3 subjects
        "recordings/subject_A_treatment.csv",
        "recordings/subject_B_treatment.csv",
        "recordings/subject_C_treatment.csv",
    ]
    
    conditions = [
        "control", "control", "control",
        "treatment", "treatment", "treatment"
    ]
    
    group_ids = [
        "subject_A", "subject_B", "subject_C",
        "subject_A", "subject_B", "subject_C"
    ]
    
    # Batch analyze
    comparator = batch_analyze_recordings(recording_files, conditions, group_ids)
    
    # Get summary by condition and group
    summary = comparator.compare_condition_and_group()
    
    print("\n\nDetailed Summary (Condition × Subject):")
    print("-" * 60)
    for condition in sorted(summary.keys()):
        print(f"\n{condition.upper()}:")
        for subject in sorted(summary[condition].keys()):
            stats = summary[condition][subject]
            print(f"  {subject}:")
            print(f"    N: {stats['n_recordings']}, "
                  f"FR: {stats['mean_firing_rate']:.2f} Hz, "
                  f"Biphasic: {stats['mean_biphasic_ratio']*100:.1f}%")
    
    # Save comprehensive report
    comparator.save_report("detailed_results.json")
    print("\n✓ Reports saved to detailed_results.json and detailed_results.csv")


def example_5_working_with_results():
    """Load and work with saved results"""
    print("\n" + "=" * 60)
    print("EXAMPLE 5: Working with Results DataFrame")
    print("=" * 60)
    
    # Create some example data first
    recording_files = [
        "recordings/ctrl_1.csv",
        "recordings/ctrl_2.csv",
        "recordings/treat_1.csv",
        "recordings/treat_2.csv",
    ]
    
    conditions = ["control", "control", "treatment", "treatment"]
    group_ids = ["subject_X", "subject_Y", "subject_X", "subject_Y"]
    
    comparator = batch_analyze_recordings(recording_files, conditions, group_ids)
    df = comparator.get_dataframe()
    
    print("\nFull Results DataFrame:")
    print(df.to_string(index=False))
    
    # Find recordings with highest firing rate
    print("\n\nRecording with highest firing rate:")
    max_fr = df.loc[df['firing_rate'].idxmax()]
    print(f"  {max_fr['filename']}: {max_fr['firing_rate']:.2f} Hz")
    
    # Find recordings with most biphasic spikes
    print("\nRecording with highest biphasic ratio:")
    max_biphasic = df.loc[df['biphasic_ratio'].idxmax()]
    print(f"  {max_biphasic['filename']}: {max_biphasic['biphasic_ratio']*100:.1f}%")
    
    # Filter by condition
    print("\n\nControl recordings only:")
    control_df = df[df['condition'] == 'control']
    print(control_df[['filename', 'spike_count', 'firing_rate', 'biphasic_ratio']].to_string(index=False))


if __name__ == "__main__":
    # Uncomment the example you want to run:
    
    # example_1_single_recording()
    # example_2_batch_analysis_same_condition()
    # example_3_compare_conditions()
    # example_4_multiple_subjects_and_conditions()
    # example_5_working_with_results()
    
    print("\nAvailable examples:")
    print("  1. Single recording analysis")
    print("  2. Batch analysis (same condition)")
    print("  3. Compare two conditions")
    print("  4. Multiple subjects × multiple conditions")
    print("  5. Working with results")
    print("\nEdit this file and uncomment the example to run it!")
