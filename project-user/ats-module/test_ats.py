import os
import sys

sys.path.insert(0, r"e:\ED\SNAP-HIRE-PROJECT\project-user\ats-module")

from analyzer.ats_scorer import ATSScorer

scorer = ATSScorer()

sample_resume = """
John Doe
Frontend Developer
Experience: 2.5 years of experience developing responsive user interfaces.
Skills: HTML, CSS, React, TypeScript.
Projects: Developed a complex SPA using React and Redux.
Education: Computer Science Degree from XYZ University.
"""

# The JD asks for frontend, which will ontology-expand to react, html, css, ui, ux, svelte, nextjs
sample_jd = """
Looking for a Frontend Developer with 3 years of experience.
Must know React, HTML, CSS, JavaScript, and Node.js.
You will work on creating UI elements and leading small frontend teams.
"""

print("Running deep analysis...")
result1 = scorer.analyze(sample_resume, sample_jd)

print("\n--- TEST RESULT ENGINE DICT ---")
import json
print(json.dumps(result1, indent=2))

result2 = scorer.analyze(sample_resume, sample_jd)

if result1['final_score'] == result2['final_score']:
    print("\nSUCCESS: Scoring logic resolved efficiently and repeatedly!")
else:
    print("\nERROR: Mismatch in consecutive run scoring.")
