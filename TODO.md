# TODO

- [X] Write test that validates a valid argument to 'scan' sub command is accepted.
- [X] Write test that validates an invalid argument to 'scan' sub command is rejected.
- [X] Use the keyring Python library to securely store user SSH credentials.
- [X] Add credential set and delete function to netbuddy 
- [X] Refine credential manager logic flow to automatically handle cases where a user does not have credentials set and they try to delete their credentials
- [X] Validate credential manager design to make sure it is implemented with best practice (will consult AI for this)
- [X] Validate overall program design to make sure it is implemented with best practice (again, will consult AI for this)
- [X] Move the YAML file to the user config folder
- [X] Fix bug where older set of credentials still show in the OS key vault when a user adds a new set of credentials
- [X] Add credential handling so `netbuddy` can only have one set of credentials at a time
- [ ] Write scan function
  - [X] Finish get_device_type()
  - [X] Write Device class
  - [X] Update `scan.py` to create Device object for each device found
  - [ ] Find out what a Pyton `socket` is, or what a `socket` is in general
  - [ ] Write list of device objects to yaml in `~.config/netbuddy/`, or similar in other operating systems
- [ ] Replace `paramiko.AutoAddPolicy()` in `set_missing_host_key_policy` with a safer host key policy: `AutoAddPolicy` accepts any unknown host key without verifying it, which leaves the connection open to a man-in-the-middle attack (e.g. load known host keys and use `RejectPolicy` or `WarningPolicy`, or save keys on first discovery and verify them afterward)
- [ ] Handle paramiko authentication exception: AuthenticationException 
