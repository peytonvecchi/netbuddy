# netbuddy

A Python command-line tool that scans a subnet over SSH and builds an inventory of network devices. Config backup, drift detection, and compliance checks are planned.

A learning project, tested in a GNS3 lab. 
Work in Progress.

## Install
```
pip install -e .
```

## Usage
```
netbuddy set-credentials # set username and password
netbuddy credential-status # check whether credentials are set
netbuddy scan <network address> # scan for SSH devices in the given subnet (in progress)
```

## Security
- The password is stored only in the OS keyring, never in a file or on the command line.
- Only the username is stored in plaintext, in the per-user config directory.
- Use a read-only account, and test in a lab first.

## Known limitations
- SSH host keys are auto-accepted. This will be replaced with a stricter policy.
