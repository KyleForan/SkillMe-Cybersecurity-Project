# PassGuard: Password Strength & Breach Checker
SkillMe Cybersecurity Internship  
Kyle Foran  

## Legal and Ethics Notice
Scanning or attacking systems you do not own or have written permission to test is illegal, and this project only runs on your own machine.
  
Included password.txt is [common.txt](https://github.com/huntergregal/wordlists/blob/master/common.txt) from [wordlists](https://github.com/huntergregal/wordlists)  
Included eff_large_wordlist.txt is [eff_large_wordlist.txt](https://www.eff.org/files/2016/07/18/eff_large_wordlist.txt) from [Electronic Frontier Foundation](https://www.eff.org/)  

# Guide
## Installation
```
git clone https://github.com/KyleForan/SkillMe-Cybersecurity-Project passguard
cd passguard

python -m venv venv

# Macos/Linux
source ./venv/bin/activate
# Windows
venv\bin\activate

pip install -r ./requirements.txt
```
  
## Usage:
Make sure the virtual enviornment is active
### CLI
`python ./passguard.py`

### WebPage
`streamlit run ./webpage.py`

The webpage is accessible on `http://localhost:8501/`, it acts as a GUI for the CLI tool with an option to generate passwords.
Generated passwords may be marked as 'Medium' from a wordlist match.

The script takes a password and scores it's strength based on length, uppercase, lowercase, digits and special characters.  
Outputs a score \['Weak', 'Medium' or 'Strong'\] and clearly labels which requirements were not met.  
  
If a password.txt file is present in the current directory it is used as wordlist to check password against.

Passwords are checked using [Have I Been Pwned](https://haveibeenpwned.com/) range API. This keeps the hash secure as only a 5 character prefix is sent. The remaining hash is compared to the results. 
This keeps the password and hash secure.

## Features
### Week 1:
- Securely accepts passwords with getpass function
- Runs checks to build a score
    - Length
    - Wordlist check
    - Character type:
        - lowercase
        - uppercase
        - digits
        - special characters
- Maps a label on total score - Weak, Medium or Strong
- Displays a neatly formatted report with hints on how to improve password
  
### Week 2:
- Calculates password entropy in bits
- Improves wordlist check to catch common words in the password
    - Only checks if match is longer than 3 characters
- Added checks for:
    - Repeating characters (atleast 3)
    - Consecutive characters (atleast 3)
    - Years (between 1950 and 2050)
    - Keyboard sequences (atleast 3)
- Added tests for all check functions and main
- Added estimated time to crack password using entropy
    - Does not take checks into consideration
  
### Week 3:
- Hashes the password with SHA-1 and displays the hash
- Queries pwnedpasswords with the first 5 characters of the hash hex
- If match is found displays the number of breaches and reduces the total score
- Custom cache function to return repeated hash prefixes 
- Added tests for pwnedpasswords query using mock patches
    - No internet required for tests.
- Tool works without internet or cache file
  
### Week 4:
- Webpage GUI
- Generate password on webpage
    - Password generated using wordlist
    - customisable options for generation
- Webpage cleanly shows results of analysis
- Passwords can be copied to clipboard
    - Passwords stay local and do not appear in logs
- Updated codebase and tests to use a Class
    - Makes retrieving scores more intuitive
    - Tool can be reused with different passwords cleanly

## Internship

This project was built during the remote [cybersecurity internship](https://www.skill-me-intern.in/internships/cybersecurity?utm_source=github&utm_medium=readme&utm_campaign=project_readme) at [SkillMe](https://www.skill-me-intern.in/?utm_source=github&utm_medium=readme). Each weekly milestone was reviewed and approved by the SkillMe team.

[![SkillMe cybersecurity internship](https://img.shields.io/static/v1?label=SkillMe&message=cybersecurity%20internship&color=4f46e5)](https://www.skill-me-intern.in/portfolio.html?student_id=3414)

Verified Proof of Work: https://www.skill-me-intern.in/portfolio.html?student_id=3414
