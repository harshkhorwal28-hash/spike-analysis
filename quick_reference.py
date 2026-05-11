"""
Quick reference guide - Copy-paste these snippets for common tasks
"""

from spike_analyzer import RecordingAnalyzer, batch_analyze_recordings
import pandas as pd

# ============================================================================
# TASK 1: Analyze a single file
# ============================================================================

def task_1():
    analyzer = RecordingAnalyzer("recording.csv", "control", "subject_1")
    metrics = analyzer.analyze()
    print(f"Spikes: {metrics.spike_count}, FR: {metrics.firing_rate:.2f} Hz")

# ============================================================================
# TASK 2: Analyze multiple files with different conditions
# ============================================================================

def task_2():
    files = ["ctrl_1.csv", "ctrl_2.csv", "treat_1.csv"]
    conds = ["control", "control", "treatment"]
    groups = ["S1", "S2", "S1"]
    
    comp = batch_analyze_recordings(files, conds, groups)
    df = comp.get_dataframe()
    print(df)

# ============================================================================
# TASK 3: Get statistics by condition
# ============================================================================

def task_3():
    files = ["ctrl_1.csv", "ctrl_2.csv", "treat_1.csv", "treat_2.csv"]
    conds = ["control", "control", "treatment", "treatment"]
    groups = ["S1", "S2", "S1", "S2"]
    
    comp = batch_analyze_recordings(files, conds, groups)
    stats = comp.compare_conditions()
    
    for condition, s in stats.items():
        print(f"{condition}: {s['mean_firing_rate']:.2f} ± {s['std_firing_rate']:.2f} Hz")

# ============================================================================
# TASK 4: Save results to file
# ============================================================================

def task_4():
    comp = batch_analyze_recordings(["ctrl_1.csv"], ["control"], ["S1"])
    comp.save_report("results.json")  # Also saves CSV

# ============================================================================
# TASK 5: Get all recordings for a specific condition
# ============================================================================

def task_5():
    comp = batch_analyze_recordings(
        ["ctrl_1.csv", "treat_1.csv"], 
        ["control", "treatment"],
        ["S1", "S1"]
    )
    df = comp.get_dataframe()
    control_data = df[df['condition'] == 'control']
    print(control_data)

# ============================================================================
# TASK 6: Compare two conditions statistically
# ============================================================================

def task_6():
    comp = batch_analyze_recordings(
        ["c1.csv", "c2.csv", "t1.csv", "t2.csv"],
        ["control", "control", "treatment", "treatment"],
        ["S1", "S2", "S1", "S2"]
    )
    
    df = comp.get_dataframe()
    ctrl = df[df['condition'] == 'control']['firing_rate']
    treat = df[df['condition'] == 'treatment']['firing_rate']
    
    print(f"Control: {ctrl.mean():.2f} ± {ctrl.std():.2f} Hz")
    print(f"Treatment: {treat.mean():.2f} ± {treat.std():.2f} Hz")

# ============================================================================
# TASK 7: Group by subject/animal
# ============================================================================

def task_7():
    comp = batch_analyze_recordings(
        ["s1_c.csv", "s1_t.csv", "s2_c.csv", "s2_t.csv"],
        ["control", "treatment", "control", "treatment"],
        ["subject_1", "subject_1", "subject_2", "subject_2"]
    )
    
    summary = comp.compare_condition_and_group()
    for cond in summary:
        for subj in summary[cond]:
            n = summary[cond][subj]['n_recordings']
            fr = summary[cond][subj]['mean_firing_rate']
            print(f"{subj} ({cond}): {fr:.2f} Hz (n={n})")

# ============================================================================
# TASK 8: Extract specific metrics to new DataFrame
# ============================================================================

def task_8():
    comp = batch_analyze_recordings(
        ["f1.csv", "f2.csv"],
        ["control", "control"],
        ["S1", "S2"]
    )
    
    df = comp.get_dataframe()
    # Select only specific columns
    subset = df[['filename', 'condition', 'group_id', 'spike_count', 'firing_rate']]
    subset.to_csv('selected_metrics.csv', index=False)

# ============================================================================
# TASK 9: Find recordings with extreme values
# ============================================================================

def task_9():
    comp = batch_analyze_recordings(
        ["f1.csv", "f2.csv", "f3.csv"],
        ["control", "control", "control"],
        ["S1", "S2", "S3"]
    )
    
    df = comp.get_dataframe()
    
    # Highest firing rate
    print("Highest FR:", df.loc[df['firing_rate'].idxmax(), 'filename'])
    
    # Lowest RMS
    print("Lowest RMS:", df.loc[df['rms_voltage'].idxmin(), 'filename'])
    
    # Most biphasic spikes
    print("Most biphasic:", df.loc[df['biphasic_ratio'].idxmax(), 'filename'])

# ============================================================================
# TASK 10: Pool data across groups with same condition
# ============================================================================

def task_10():
    # Multiple subjects, same condition
    comp = batch_analyze_recordings(
        ["s1.csv", "s2.csv", "s3.csv"],
        ["control", "control", "control"],
        ["subj_A", "subj_B", "subj_C"]
    )
    
    df = comp.get_dataframe()
    # Pool all data for this condition
    print(f"N recordings: {len(df)}")
    print(f"Mean FR: {df['firing_rate'].mean():.2f} Hz")
    print(f"Total spikes: {df['spike_count'].sum()}")
    print(f"Mean biphasic: {df['biphasic_ratio'].mean()*100:.1f}%")

# ============================================================================
# TASK 11: Export for statistics software (R, SPSS, etc.)
# ============================================================================

def task_11():
    comp = batch_analyze_recordings(
        ["c1.csv", "c2.csv", "t1.csv", "t2.csv"],
        ["control", "control", "treatment", "treatment"],
        ["S1", "S2", "S1", "S2"]
    )
    
    # Save as CSV for R/SPSS/Excel
    df = comp.get_dataframe()
    df.to_csv('analysis_data.csv', index=False)
    print("Ready for statistical analysis")

# ============================================================================
# TASK 12: Compute additional metrics from results
# ============================================================================

def task_12():
    comp = batch_analyze_recordings(
        ["f1.csv", "f2.csv"],
        ["control", "control"],
        ["S1", "S2"]
    )
    
    df = comp.get_dataframe()
    
    # Add new calculated columns
    df['biphasic_per_second'] = df['biphasic_count'] / df['duration_seconds']
    df['triphasic_per_second'] = df['triphasic_count'] / df['duration_seconds']
    df['waveform_quality'] = df['mean_amplitude'] / df['rms_voltage']
    
    print(df[['filename', 'biphasic_per_second', 'triphasic_per_second', 'waveform_quality']])


if __name__ == "__main__":
    print("Quick Reference - 12 Common Tasks")
    print("=================================")
    print("\nEdit and run individual task_N() functions")
    print("\nExample: task_1() - Analyze a single file")
    print("         task_3() - Get statistics by condition")
    print("         task_12() - Compute additional metrics")
