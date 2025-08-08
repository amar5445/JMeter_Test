import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime

# ======== CONFIGURATION ========
RESULTS_FILE = r"C:\Users\jpaka\OneDrive\Documents\JMeter_Test\Sample_Raw_Data_File\summary.csv"  # Change to your JMeter CSV/JTL file
REPORT_HTML = "jmeter_report.html"

# ======== LOAD DATA ========
df = pd.read_csv(RESULTS_FILE)
df.columns = [c.strip() for c in df.columns]

# Convert timestamps to datetime for charts
df['timeStamp'] = pd.to_datetime(df['timeStamp'], unit='ms')

# ======== METRICS CALCULATION ========
metrics = {}
metrics['Total Requests'] = len(df)
metrics['Total Successful Requests'] = df['success'].sum()
metrics['Error Rate (%)'] = round(((~df['success']).sum() / len(df)) * 100, 2)

metrics['Average Response Time (ms)'] = round(df['elapsed'].mean(), 2)
metrics['Median Response Time (ms)'] = round(df['elapsed'].median(), 2)
metrics['90th Percentile (ms)'] = round(df['elapsed'].quantile(0.90), 2)
metrics['95th Percentile (ms)'] = round(df['elapsed'].quantile(0.95), 2)
metrics['99th Percentile (ms)'] = round(df['elapsed'].quantile(0.99), 2)
metrics['Min Response Time (ms)'] = df['elapsed'].min()
metrics['Max Response Time (ms)'] = df['elapsed'].max()

# Test duration
test_duration_sec = (df['timeStamp'].max() - df['timeStamp'].min()).total_seconds()
metrics['Test Duration (sec)'] = round(test_duration_sec, 2)
metrics['Throughput (req/sec)'] = round(len(df) / test_duration_sec, 2)

# Data transfer
if 'bytes' in df.columns:
    metrics['Total Data Transferred (KB)'] = round(df['bytes'].sum() / 1024, 2)
    metrics['Data Transfer Rate (KB/sec)'] = round((df['bytes'].sum() / 1024) / test_duration_sec, 2)

# ======== SAVE METRICS CSV ========
pd.DataFrame([metrics]).to_csv("jmeter_metrics_summary.csv", index=False)

# ======== PLOTS ========
sns.set(style="whitegrid")

# Response Time Over Time
plt.figure(figsize=(10, 5))
plt.plot(df['timeStamp'], df['elapsed'], color='blue', alpha=0.6)
plt.title("Response Time Over Time")
plt.xlabel("Time")
plt.ylabel("Response Time (ms)")
plt.tight_layout()
plt.savefig("response_time_over_time.png")
plt.close()

# Throughput Over Time
df_throughput = df.groupby(pd.Grouper(key='timeStamp', freq='1S')).size()
plt.figure(figsize=(10, 5))
plt.plot(df_throughput.index, df_throughput.values, color='green')
plt.title("Throughput (Requests/sec) Over Time")
plt.xlabel("Time")
plt.ylabel("Requests/sec")
plt.tight_layout()
plt.savefig("throughput_over_time.png")
plt.close()

# Response Time Distribution
plt.figure(figsize=(8, 5))
sns.histplot(df['elapsed'], bins=50, color='purple', kde=True)
plt.title("Response Time Distribution")
plt.xlabel("Response Time (ms)")
plt.ylabel("Frequency")
plt.tight_layout()
plt.savefig("response_time_distribution.png")
plt.close()

# ======== GENERATE HTML REPORT ========
with open(REPORT_HTML, "w") as f:
    f.write("<html><head><title>JMeter Metrics Summary</title></head><body>")
    f.write("<h1>JMeter Metrics Summary</h1>")
    f.write("<table border='1' cellpadding='5'>")
    for k, v in metrics.items():
        f.write(f"<tr><td><b>{k}</b></td><td>{v}</td></tr>")
    f.write("</table><br>")
    f.write("<h2>Charts</h2>")
    f.write("<img src='response_time_over_time.png' width='800'><br><br>")
    f.write("<img src='throughput_over_time.png' width='800'><br><br>")
    f.write("<img src='response_time_distribution.png' width='800'><br><br>")
    f.write("</body></html>")

print("✅ Report generated:")
print(f" - Metrics CSV: jmeter_metrics_summary.csv")
print(f" - HTML Report: {REPORT_HTML}")
print(f" - Charts: response_time_over_time.png, throughput_over_time.png, response_time_distribution.png")
