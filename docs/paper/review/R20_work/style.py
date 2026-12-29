import re,pathlib
R=pathlib.Path(__file__).resolve().parents[3]/'paper/report'
F="r_abstract r_intro r_setting r_translation r_content r_tests r_classifier r_attacker r_related r_limits app_codex a_attacker a_audit a_classifier a_commands a_limits a_misc a_plan a_related a_review".split()
lab,ref=set(),set()
P=R.parent
allf=[R/f'{f}.tex' for f in F]+[R/'report.tex',P/'app_power.tex',P/'app_lean.tex',P/'app_vthree.tex']
for f in allf:
    t=f.read_text(); lab|=set(re.findall(r'\\label\{([^}]*)\}',t)); ref|=set(re.findall(r'\\ref\{([^}]*)\}',t))
    if '\u2014' in t or re.search(r'(?<!-)---(?!-)',t): print('em-dash',f.name)
print('missing labels',ref-lab); print('labels never used',sorted(lab-ref))
bib=set(re.findall(r'@\w+\{([^,]+),',(P/'refs.bib').read_text())); c={x.strip() for f in allf for g in re.findall(r'\\cite[pt]?\{([^}]*)\}',f.read_text()) for x in g.split(',')}
print('missing citations',c-bib)
for f in F:
    t=(R/f'{f}.tex').read_text()
    for w in re.findall(r'(?i)\b(?:safe|verified|proven|provably|robust|first|human|independent)\b[^.]{0,40}',t): print('WORD',f,w[:60].replace('\n',' '))
for f in "r_abstract r_intro r_translation app_codex".split():
    t=re.sub(r'(?m)^%.*$','',(R/f'{f}.tex').read_text()); t=re.sub(r'\\(?:sub)*section\{[^}]*\}|\\label\{[^}]*\}|\\begin\{(?:table|enumerate|itemize|abstract)\}(?:\[[^\]]*\])?|\\end\{\w+\}|\\centering\\small|\\(?:resizebox|input).*','\n\n',t)
    t=re.sub(r'\\ref\{[^}]*\}','X',t); t=re.sub(r'\\(?:emph|texttt|paragraph|caption)\{([^{}]*(?:\{\}[^{}]*)*)\}',r'\1',t); t=re.sub(r'\\item','\n\n',t)
    t=re.sub(r'(\\[A-Za-z]+)\{\}',r'\1',t)
    for s in re.split(r'(?<=[.:?])\s+|\n\n',t):
        n=len([w for w in s.split() if re.search(r'\w',w)])
        if n>25: print(n,f,' '.join(s.split()))
