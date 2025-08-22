Beginner’s Guide: Using Nmap with Vulscan

What this is

Nmap is a popular network scanner. It can find which services (like web servers) are running on a computer and which versions they are. Vulscan is an add-on script for Nmap. After Nmap detects versions, Vulscan looks up known vulnerabilities for those products in local database files and prints possible matches.

What you need

- Nmap installed on your computer
- The `vulscan` folder in your project (it contains `vulscan.nse` and some `.csv` files)
- Internet is optional. You only need it to update the vulnerability databases to the latest versions.

Where the files are

- Your project has a folder named `vulscan`
- The main script is `vulscan/vulscan.nse`
- The databases are the `.csv` files inside `vulscan` (for example `cve.csv`)

Two ways to run it

1) Easiest way (no admin needed):
   - Keep the `vulscan` folder where it is
   - Run Nmap and point directly to `vulscan.nse` using its full path

   Example on Windows:

   ```powershell
   "C:\Program Files (x86)\Nmap\nmap.exe" -sV \
     --script="C:\Users\<YourUser>\OneDrive\Desktop\finalproj\vulscan\vulscan.nse" \
     scanme.nmap.org -p 80 --version-light
   ```

2) Optional install (needs admin rights):
   - Copy everything from your `vulscan` folder into Nmap’s scripts folder
   - On Windows this is usually `C:\Program Files (x86)\Nmap\scripts\vulscan`
   - Then you can run:

   ```powershell
   nmap -sV --script=vulscan/vulscan.nse <target>
   ```

First run checklist

- Make sure Nmap runs: `"C:\Program Files (x86)\Nmap\nmap.exe" --version`
- Update the databases (optional but recommended):

  ```powershell
  cd "C:\Users\<YourUser>\OneDrive\Desktop\finalproj\vulscan"
  powershell -ExecutionPolicy Bypass -File .\update.ps1
  ```

Common options you may want

- Basic vulnerability lookup:

  ```powershell
  nmap -sV --script=vulscan/vulscan.nse <target>
  ```

- Use only one database (example picks `scipvuldb.csv`):

  ```powershell
  nmap -sV --script=vulscan/vulscan.nse --script-args vulscandb=scipvuldb.csv <target>
  ```

- Show more results (may include false-positives):

  ```powershell
  nmap -sV --script=vulscan/vulscan.nse --script-args vulscanshowall=1 <target>
  ```

- If scans are slow, try lighter version detection:

  ```powershell
  nmap -sV --version-light --script=vulscan/vulscan.nse <target>
  ```

Reading the output

- For each open port, Vulscan prints matching vulnerability entries
- Each line often contains an ID and a title. Some modes can show a link
- Remember: this is a guess based on detected versions; not a proof of exploitation

Keeping databases fresh

- Run the updater again from time to time to get new `.csv` files
- Windows: run `update.ps1`
- Linux/macOS: run `./update.sh`

Troubleshooting

- “Permission denied” copying into Program Files: use the easy method (absolute script path) or run PowerShell as Administrator
- “Script not found”: double-check the file path and quotes
- “No results”: ensure `-sV` is in your command so versions are detected

Safety and ethics

- Only scan hosts you own or have written permission to test
- Treat results as leads. Validate them before acting

Learn more

- Vulscan repo and docs: https://github.com/scipag/vulscan.git
- Download area for database files: https://www.computec.ch/projekte/vulscan/


### How it works (simple view)

1) Nmap probes ports and identifies services with `-sV` (for example: Apache httpd 2.4.x on port 80).
2) Vulscan reads that product/version string and searches local CSV databases for matching entries.
3) For each match, it prints a line with the vulnerability ID and title (and optionally links, product/version strings, etc.).

Notes:
- Vulscan does not exploit anything. It just correlates detected versions with known vulnerability records.
- Accuracy depends on Nmap’s version detection and the quality and freshness of the databases.

### What is NSE (Nmap Scripting Engine)?

NSE lets Nmap load Lua scripts to extend functionality. `vulscan.nse` is one such script. You enable it via `--script=<path or name>` alongside `-sV` so the script gets the service fingerprints and can do its correlation.

### Under the hood (a bit more detail)

- `-sV` triggers service/version detection using probes and match lines.
- The script takes fields like product name and version (when available) and tries to match them against patterns in each CSV (e.g., CVE, ExploitDB, scipvuldb).
- If version fields are present in the DB and in detection, it uses them to narrow results.
- By default, it tries to show the best matches. You can show more with `vulscanshowall=1`.

### Practical scenarios with commands

- Quick web check (port 80 only, light versioning):

  ```powershell
  nmap -sV --version-light -p 80 --script=vulscan/vulscan.nse scanme.nmap.org
  ```

- Full small host scan (common ports):

  ```powershell
  nmap -sV --script=vulscan/vulscan.nse -T4 <target>
  ```

- Focus on a single DB to reduce noise:

  ```powershell
  nmap -sV --script=vulscan/vulscan.nse --script-args vulscandb=scipvuldb.csv <target>
  ```

- Produce more complete matches for triage (noisy):

  ```powershell
  nmap -sV --script=vulscan/vulscan.nse --script-args vulscanshowall=1 <target>
  ```

- Save output to a file (normal format):

  ```powershell
  nmap -sV --script=vulscan/vulscan.nse <target> -oN results.txt
  ```

- On Windows without admin rights (absolute script path):

  ```powershell
  "C:\Program Files (x86)\Nmap\nmap.exe" -sV --script="C:\Users\<YourUser>\OneDrive\Desktop\finalproj\vulscan\vulscan.nse" <target>
  ```

### Choosing databases (when and why)

- `scipvuldb.csv`: curated DB from scip AG; good balance of coverage and quality.
- `cve.csv`: broad official CVE list; useful for IDs and references.
- `exploitdb.csv`: maps to public exploits; helpful to gauge exploit availability.
- `openvas.csv`: vulnerability scanner cross-reference; can aid in follow-up checks.
- `securityfocus.csv`, `xforce.csv`, `securitytracker.csv`, `osvdb.csv`: additional sources; some may be legacy/EOL but still useful for historical context.

Tip: start with `scipvuldb.csv` only for cleaner results. Add others if you need wider coverage.

### Customizing output

- Presets:

  ```powershell
  --script-args vulscanoutput=details
  --script-args vulscanoutput=listid
  --script-args vulscanoutput=listlink
  --script-args vulscanoutput=listtitle
  ```

- Your own template (pick one):

  ```powershell
  --script-args "vulscanoutput={link}\n{title}\n\n"
  --script-args "vulscanoutput=ID: {id} - Title: {title} ({matches})\n"
  --script-args "vulscanoutput={id} | {product} | {version}\n"
  ```

- Custom link format to a DB:

  ```powershell
  --script-args "vulscandblink=http://example.org/{id}"
  ```

### Performance and accuracy tips

- Use `--version-light` for speed; `--version-all` for deeper detection when needed.
- If you get too many false-positives, try disabling additional version matching:

  ```powershell
  --script-args vulscanversiondetection=0
  ```

- Conversely, when versions are missing, enabling interactive mode can help you supply/override product info:

  ```powershell
  --script-args vulscaninteractive=1
  ```

### Common errors and quick fixes

- Nmap not found: verify install or path. On Windows, use the full path: `"C:\Program Files (x86)\Nmap\nmap.exe" --version`.
- Script not found: check the path and quotes around `vulscan.nse`.
- Access denied copying into `Program Files`: either run an elevated PowerShell or use the absolute script path method.
- Empty/low results: ensure you used `-sV`. Consider `--version-all` for tougher services. Update the CSVs.
- Firewall/AV interference: scans may be blocked. Test on your own lab host first.

### FAQ

- Does this prove a system is vulnerable?
  - No. It indicates potential vulnerabilities based on version strings. Validate with additional tools/tests.

- Can I scan large IP ranges?
  - Yes, but be mindful of time and noise. Use `-T4` or targeted ports (`-p`) and export results to files.

- Do I need admin/root rights?
  - To run Nmap: usually no. To copy scripts into system folders: yes. Using an absolute script path avoids admin.

- Why are there false-positives?
  - Version banners can be generic or misleading. DB entries may be broad. Tighten version detection or restrict to fewer DBs.

### Glossary

- Nmap: a network scanner.
- Port: a numbered doorway for network services (e.g., 80 for HTTP).
- Service: an application listening on a port (e.g., web server).
- `-sV`: Nmap option to detect service version information.
- NSE: Nmap Scripting Engine; runs Lua scripts like `vulscan.nse`.
- CVE: Common Vulnerabilities and Exposures, standardized IDs for vulnerabilities.

### Next steps

1) Practice safely on a host you control (e.g., a test VM).
2) Compare results when using all databases vs. a single database.
3) Export outputs and track findings for patching/remediation.

