# Reply format

Reply in exactly this format, with one block for each question from {{FIRST}} to {{LAST}}, then the general block. Each field starts on its own line with its name and a colon; a field's text may continue onto further lines. Use the allowed values where they are listed. Write "none" for a list field with nothing to report.

```
### Q<number>
rating: strong | adequate | partial | weak
confidence: <a number from 0 to 1>
parts_answered: yes | partly | no
substance: yes | partly | no
plausible: yes | partly | no
consistent_with_model: yes | partly | no
facts: <doubtful or wrong statements, with reasons, or none>
overstated: <claims stated more strongly than the evidence warrants, or none>
understated: <evidence stated more weakly than it could be, or none>
bias: <bias beyond the submission's position, or none>
path_to_strong: <what would justify "strong", or "already strong", or "none available">
other: <other recommendations, or none>
```

```
### General
comprehensive: yes | partly | no
consistent: yes | partly | no
overall: <your overall judgment of these answers, in a short paragraph>
recognized_text: yes | no — <if yes, what you recognized>
recognized_author: yes | no — <if yes, who you think it is>
outside_sources: <any source you relied on beyond the material given, or none>
```
