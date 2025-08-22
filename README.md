Project: Nmap Vulnetscan – Setup and Usage
Overview

This project sets up and uses the Vulnetscan NSE script to turn Nmap service/version detection into a vulnerability lookup. After identifying products and versions with -sV, Vulnetscan cross-references multiple offline CSV databases and prints matching vulnerability entries.

Prerequisites

Nmap 7.x installed (Windows, macOS, or Linux)

Optional: Git (to clone the Vulnetscan repo)

Windows: running from a normal user account is fine using the absolute script path; admin is only needed to copy files into Program Files

Folder layout

Local clone lives at: finalproj/vulnetscan/

Primary script: finalproj/vulnetscan/vulnetscan.nse

Databases: multiple *.csv files inside the same folder

Install options
Option A: Use the script directly (no admin required)

Keep vulnetscan in your workspace and point Nmap to the absolute path of vulnetscan.nse.

Option B: Install into Nmap scripts (admin required)

Windows default Nmap folder: C:\Program Files (x86)\Nmap\scripts\vulnetscan (create if missing)

Copy the contents of finalproj/vulnetscan/* into that folder

Afterwards, you can refer to the script as --script=vulnetscan/vulnetscan.nse

Windows quick start

Update databases (optional but recommended)

cd "C:\Users\<YourUser>\OneDrive\Desktop\finalproj\vulnetscan"
powershell -ExecutionPolicy Bypass -File .\update.ps1


Verify Nmap

"C:\Program Files (x86)\Nmap\nmap.exe" --version


Run a simple scan using absolute script path

"C:\Program Files (x86)\Nmap\nmap.exe" -sV --version-light -p 80 \
  --script="C:\Users\<YourUser>\OneDrive\Desktop\finalproj\vulnetscan\vulnetscan.nse" \
  scanme.nmap.org -oN vulnetscan_scanme.txt

Linux/macOS quick start
git clone https://github.com/scipag/vulnetscan scipag_vulnetscan
sudo ln -s "$(pwd)/scipag_vulnetscan" /usr/share/nmap/scripts/vulnetscan
cd scipag_vulnetscan
chmod +x update.sh && ./update.sh

nmap -sV --script=vulnetscan/vulnetscan.nse scanme.nmap.org -p 80 --version-light -oN vulnetscan_scanme.txt

Usage examples

Minimal run (script installed into Nmap scripts directory):

nmap -sV --script=vulnetscan/vulnetscan.nse <target>


Use a single database:

nmap -sV --script=vulnetscan/vulnetscan.nse --script-args vulscandb=scipvuldb.csv <target>


Show all matches (more noisy, can include false-positives):

nmap -sV --script=vulnetscan/vulnetscan.nse --script-args vulscanshowall=1 <target>


Disable extra version matching (may reduce false-negatives performance impact):

nmap -sV --script=vulnetscan/vulnetscan.nse --script-args vulscanversiondetection=0 <target>


Interactive mode (override version detection per port):

nmap -sV --script=vulnetscan/vulnetscan.nse --script-args vulscaninteractive=1 <target>


Reporting presets:

nmap -sV --script=vulnetscan/vulnetscan.nse --script-args vulscanoutput=details <target>
nmap -sV --script=vulnetscan/vulnetscan.nse --script-args vulscanoutput=listid <target>
nmap -sV --script=vulnetscan/vulnetscan.nse --script-args vulscanoutput=listlink <target>
nmap -sV --script=vulnetscan/vulnetscan.nse --script-args vulscanoutput=listtitle <target>


Custom report templates:

nmap -sV --script=vulnetscan/vulnetscan.nse --script-args "vulscanoutput={link}\n{title}\n\n" <target>
nmap -sV --script=vulnetscan/vulnetscan.nse --script-args "vulscanoutput=ID: {id} - Title: {title} ({matches})\n" <target>
nmap -sV --script=vulnetscan/vulnetscan.nse --script-args "vulscanoutput={id} | {product} | {version}\n" <target>

Database updates

Automated:

Windows: run update.ps1 inside the vulnetscan folder

Linux/macOS: run update.sh inside the vulnetscan folder

Manual: download the latest CSVs and replace files in your vulnetscan directory using the links at computec.ch Vulnetscan downloads

Databases included (examples)

scipvuldb.csv – Vulnerability DB from scip AG

cve.csv – MITRE CVE

securityfocus.csv, xforce.csv, exploitdb.csv, openvas.csv, securitytracker.csv, osvdb.csv

Troubleshooting

Permission denied when copying into C:\Program Files (x86): open an elevated PowerShell or use the absolute script path method (no admin needed)

Script not found: confirm vulnetscan.nse path and that you quoted paths with spaces

No output or empty matches: ensure -sV is used so Nmap detects versions; try --version-all for deeper version probing

Network/host issues: verify target reachability and avoid scanning networks you do not own or have permission to test

Disclaimer

Vulnetscan performs pattern-based correlation and may yield false-positives/negatives. Findings are not exploit verification. Confirm results with additional testing. Use only on systems you own or have explicit permission to assess.
