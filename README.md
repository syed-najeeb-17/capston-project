Project: Nmap Vulscan – Setup and Usage

Overview

This project sets up and uses the Vulscan NSE script to turn Nmap service/version detection into a vulnerability lookup. After identifying products and versions with -sV, Vulscan cross-references multiple offline CSV databases and prints matching vulnerability entries.

Key references

- Vulscan repository and README: [scipag/vulscan](https://github.com/scipag/vulscan.git)
- Official update CSVs: [computec.ch Vulscan downloads](https://www.computec.ch/projekte/vulscan/)

Prerequisites

- Nmap 7.x installed (Windows, macOS, or Linux)
- Optional: Git (to clone the Vulscan repo)
- Windows: running from a normal user account is fine using the absolute script path; admin is only needed to copy files into Program Files

Folder layout

- Local clone lives at: `finalproj/vulscan/`
- Primary script: `finalproj/vulscan/vulscan.nse`
- Databases: multiple `*.csv` files inside the same folder

Install options

Option A: Use the script directly (no admin required)

- Keep `vulscan` in your workspace and point Nmap to the absolute path of `vulscan.nse`.

Option B: Install into Nmap scripts (admin required)

- Windows default Nmap folder: `C:\Program Files (x86)\Nmap\scripts\vulscan` (create if missing)
- Copy the contents of `finalproj/vulscan/*` into that folder
- Afterwards, you can refer to the script as `--script=vulscan/vulscan.nse`

Windows quick start

1) Update databases (optional but recommended)

```powershell
cd "C:\Users\<YourUser>\OneDrive\Desktop\finalproj\vulscan"
powershell -ExecutionPolicy Bypass -File .\update.ps1
```

2) Verify Nmap

```powershell
"C:\Program Files (x86)\Nmap\nmap.exe" --version
```

3) Run a simple scan using absolute script path

```powershell
"C:\Program Files (x86)\Nmap\nmap.exe" -sV --version-light -p 80 \
  --script="C:\Users\<YourUser>\OneDrive\Desktop\finalproj\vulscan\vulscan.nse" \
  scanme.nmap.org -oN vulscan_scanme.txt
```

Linux/macOS quick start

```bash
git clone https://github.com/scipag/vulscan scipag_vulscan
sudo ln -s "$(pwd)/scipag_vulscan" /usr/share/nmap/scripts/vulscan
cd scipag_vulscan
chmod +x update.sh && ./update.sh

nmap -sV --script=vulscan/vulscan.nse scanme.nmap.org -p 80 --version-light -oN vulscan_scanme.txt
```

Usage examples

- Minimal run (script installed into Nmap scripts directory):

```bash
nmap -sV --script=vulscan/vulscan.nse <target>
```

- Use a single database:

```bash
nmap -sV --script=vulscan/vulscan.nse --script-args vulscandb=scipvuldb.csv <target>
```

- Show all matches (more noisy, can include false-positives):

```bash
nmap -sV --script=vulscan/vulscan.nse --script-args vulscanshowall=1 <target>
```

- Disable extra version matching (may reduce false-negatives performance impact):

```bash
nmap -sV --script=vulscan/vulscan.nse --script-args vulscanversiondetection=0 <target>
```

- Interactive mode (override version detection per port):

```bash
nmap -sV --script=vulscan/vulscan.nse --script-args vulscaninteractive=1 <target>
```

- Reporting presets:

```bash
nmap -sV --script=vulscan/vulscan.nse --script-args vulscanoutput=details <target>
nmap -sV --script=vulscan/vulscan.nse --script-args vulscanoutput=listid <target>
nmap -sV --script=vulscan/vulscan.nse --script-args vulscanoutput=listlink <target>
nmap -sV --script=vulscan/vulscan.nse --script-args vulscanoutput=listtitle <target>
```

- Custom report templates:

```bash
nmap -sV --script=vulscan/vulscan.nse --script-args "vulscanoutput={link}\n{title}\n\n" <target>
nmap -sV --script=vulscan/vulscan.nse --script-args "vulscanoutput=ID: {id} - Title: {title} ({matches})\n" <target>
nmap -sV --script=vulscan/vulscan.nse --script-args "vulscanoutput={id} | {product} | {version}\n" <target>
```

Database updates

- Automated:
  - Windows: run `update.ps1` inside the `vulscan` folder
  - Linux/macOS: run `update.sh` inside the `vulscan` folder

- Manual: download the latest CSVs and replace files in your `vulscan` directory using the links at [computec.ch Vulscan downloads](https://www.computec.ch/projekte/vulscan/)

Databases included (examples)

- `scipvuldb.csv` – Vulnerability DB from scip AG
- `cve.csv` – MITRE CVE
- `securityfocus.csv`, `xforce.csv`, `exploitdb.csv`, `openvas.csv`, `securitytracker.csv`, `osvdb.csv`

Troubleshooting

- Permission denied when copying into `C:\Program Files (x86)`: open an elevated PowerShell or use the absolute script path method (no admin needed)
- Script not found: confirm `vulscan.nse` path and that you quoted paths with spaces
- No output or empty matches: ensure `-sV` is used so Nmap detects versions; try `--version-all` for deeper version probing
- Network/host issues: verify target reachability and avoid scanning networks you do not own or have permission to test

Disclaimer

Vulscan performs pattern-based correlation and may yield false-positives/negatives. Findings are not exploit verification. Confirm results with additional testing. Use only on systems you own or have explicit permission to assess.

Credits and license

- Vulscan by scip AG – see [scipag/vulscan](https://github.com/scipag/vulscan.git) and included `COPYING.TXT` for license details.


