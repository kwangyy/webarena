Task data problems found (webarena's test.raw.json is unmodified; grading left unchanged):
- 590, 591, 592: the task text says 2023, the reference answer wants 2030. An agent that follows the text scores 0.
- 658, 659: the reference wants assignee "Roshan Jossey"; this image shows that user as "Roshan Jossy" (seen in the 658 run).
- 441-445: the harness types "<" as ">", so a typed <title> tag comes out wrong.
- 660: the grader wants the final URL to contain /byteblaze/dotfiles/-/tree/main and also reads the new issue from that same page; the two cannot both hold. The issue itself was right (title, due date, assignee).
- 293-297 (readers): the reference wants an SSH clone address on metis.lti.cs.cmu.edu:2222, this site shows git@localhost:... An agent that copies the address shown scores 0 (both agents, both passes). In pass b, 297 also had the wrong project.
