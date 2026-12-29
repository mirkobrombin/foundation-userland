# Security policy

Security fixes go into the latest version on `main`. There is no release yet.

Report a vulnerability with GitHub's private vulnerability reporting form under the repository
Security tab. Do not open a public report before a fix or disclosure date is agreed. Include the
commit, the distribution and architecture, the command line, a minimal input, and the expected
impact.

I aim to acknowledge a complete report within seven calendar days. The commit that fixes the report
credits the reporter unless anonymity is requested.

Reports about memory safety, files that are read, written or removed without being asked for,
permissions of created files, races on file names, and output that runs code in a terminal or a
shell are in scope. A difference from GNU without such an effect is an ordinary bug.
