# PassGuard: Password Strength & Breach Checker
SkillMe Cybersecurity Internship  
Kyle Foran  

## Legal and Ethics Notice
Scanning or attacking systems you do not own or have written permission to test is illegal, and this project only runs on your own machine.
  
Included password.txt is the first 100 entries of [Passwords/Common-Credentials/Pwdb_top-1000.txt](https://github.com/danielmiessler/SecLists/blob/master/Passwords/Common-Credentials/Pwdb_top-1000.txt)  from [SecLists](https://github.com/danielmiessler/SecLists/)  
# Guide
## Usage:
`python ./passguard.py`
  
The script takes a password and scores it's strength based on length, uppercase, lowercase, digits and special characters.  
Outputs a score \['Weak', 'Medium' or 'Strong'\] and clearly labels which requirements were not met.  
  
If a password.txt file is present in the current directory it is used as wordlist to check password against.

## Internship

This project was built during the remote [cybersecurity internship](https://www.skill-me-intern.in/internships/cybersecurity?utm_source=github&utm_medium=readme&utm_campaign=project_readme) at [SkillMe](https://www.skill-me-intern.in/?utm_source=github&utm_medium=readme). Each weekly milestone was reviewed and approved by the SkillMe team.

[![SkillMe cybersecurity internship](https://img.shields.io/static/v1?label=SkillMe&message=cybersecurity%20internship&color=4f46e5)](https://www.skill-me-intern.in/portfolio.html?student_id=3414)

Verified Proof of Work: https://www.skill-me-intern.in/portfolio.html?student_id=3414
