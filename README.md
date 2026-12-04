# Python Port Scanner

A simple multithreaded TCP port scanner with banner grabbing, written in Python using only the standard library. Built as a learning project while studying cybersecurity and networking, with AI assistance.

## What it does

- Resolves a hostname to an IP address
- Tries a full TCP connection to each port in a range
- Scans many ports at once using a thread pool
- Prints each open port with its common service name (for example, 80 = http)
- Grabs the service banner from each open port to help identify the software running on it

## Requirements

- Python 3.8 or newer
- No extra packages needed

## Usage

```
python port_scanner.py <target> [-s START] [-e END] [-t THREADS] [--timeout SECONDS]
```

| Option | Description | Default |
|---|---|---|
| `target` | IP address or hostname to scan | required |
| `-s`, `--start` | First port to scan | 1 |
| `-e`, `--end` | Last port to scan | 1024 |
| `-t`, `--threads` | Number of worker threads | 100 |
| `--timeout` | Seconds to wait for each port | 1.0 |

### Examples

Scan your own computer:

```
python port_scanner.py 127.0.0.1
```

Scan the Nmap practice server:

```
python port_scanner.py scanme.nmap.org
```

Scan a custom port range, faster:

```
python port_scanner.py 127.0.0.1 -s 1 -e 5000 -t 200 --timeout 0.5
```

## Example output

Scanning my own computer. Some services, such as these Windows ports, don't send a banner, so that column stays empty:

```
Scanning 127.0.0.1 (127.0.0.1) ports 1-1024
  [OPEN] 135    epmap
  [OPEN] 445    microsoft-ds

Done. 2 open port(s) found in 11.1s
```

Scanning a local test web server (started with `python -m http.server 8000 --bind 127.0.0.1`), where the banner shows the server software:

```
Scanning 127.0.0.1 (127.0.0.1) ports 8000-8000
  [OPEN] 8000   unknown         Server: SimpleHTTP Python/3.15.2

Done. 1 open port(s) found in 0.2s
```

## How it works

1. `socket.gethostbyname()` converts the target to an IP address.
2. `socket.connect_ex()` attempts a TCP connection. A return value of `0` means the port is open.
3. `ThreadPoolExecutor` runs many connection attempts in parallel, which makes the scan much faster.
4. `socket.getservbyport()` looks up the service name for each open port.
5. Banner grabbing: for each open port, the scanner opens a connection and reads the first response. Services such as SSH announce their software and version on connect. Web servers stay silent until asked, so for common web ports (80, 8000, 8080) the scanner sends a small `HEAD` request and reads the `Server:` header.

## Ideas for improvement

- Saving results to a file (CSV or JSON)
- Banner grabbing for more protocols, such as HTTPS
- UDP scanning
- SYN (half-open) scanning with `scapy`

## Disclaimer

This tool is for **educational purposes only**. Only scan systems that you own or have explicit permission to test. Scanning systems without permission may be illegal. `scanme.nmap.org` is provided by the Nmap project for practice scanning.

## License

MIT
