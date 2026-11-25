# TODO

- [X] Write test that validates a valid argument to 'scan' sub command is accepted.
- [X] Write test that validates an invalid argument to 'scan' sub command is rejected.
- [X] Use the keyring Python library to securely store user SSH credentials.
- [X] Add credential set and delete function to netbuddy 
- [X] Refine credential manager logic flow to automatically handle cases where a user does not have credentials set and they try to delete their credentials
- [X] Validate credential manager design to make sure it is implemented with best practice (will consult AI for this)
- [X] Validate overall program design to make sure it is implemented with best practice (again, will consult AI for this)
- [X] Move the YAML file to the user config folder
- [ ] Fix bare `except: ` in `check_credentials()` (`credential_manager.py`) 
  - [X] Add FileNotFoundError exception in `check_credentials()` function
  - [ ] Add `if` statement to check if data loaded from `credential_username.yaml` is loaded correctly (i.e., data is not `None`, and `username` is in data).
- [ ] Get baseline knowledge of how to write proper unit tests by following [this tutorial](https://www.youtube.com/watch?v=cHYq1MRoyI0&t=33s)
- [ ] Write all necessary tests before adding more code to `netbuddy`
- [ ] Write logic that handles when a returned keyring password is None
