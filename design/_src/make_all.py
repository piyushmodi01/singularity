import subprocess,sys,pathlib
P=pathlib.Path(__file__).resolve().parents[2]
keep='--keep-going' in sys.argv
steps=[['python3','components/sync_version.py'],['python3','tokens/build.py'],['python3','tokens/check.py'],['python3','components/build.py'],['python3','components/check_components.py'],['python3','components/build_skill_refs.py'],['python3','design/_src/make_docs.py'],['python3','design/_src/make_standards.py'],['python3','design/_src/make_tokens.py'],['python3','design/_src/make_logo_page.py'],['python3','design/_src/make_pages.py'],['python3','design/_src/make_agent_kit.py'],['python3','design/_src/make_starter.py'],['python3','design/_src/make_readme.py'],['python3','design/_src/make_app.py'],['python3','components/check_app.py'],['node','packages/scripts/sync.mjs'],['python3','packages/scripts/gen_skill.py'],['python3','components/check_leaks.py'],['python3','components/check_version.py'],['python3','components/check_tests.py'],['python3','components/check_runtime.py'],['python3','components/test_agent_kit.py'],['python3','components/check_pills.py','--quick'],['python3','components/check_responsive.py','--quick']]
SOFT=('components/check_pills.py','components/check_responsive.py')
bad=[]
for s in steps:
    r=subprocess.run(s,cwd=P,capture_output=True,text=True);last=(r.stdout.strip().splitlines() or [''])[-1]
    print(('ok   ' if r.returncode==0 else 'FAIL ')+' '.join(s[1:])+'  '+last)
    if r.returncode and s[1] in SOFT:
        print(r.stdout[-1600:],r.stderr[-800:]);print('     (non-fatal: browser check, run it again before release)');continue
    if r.returncode:
        print(r.stdout[-1600:],r.stderr[-800:]);bad.append(s[1])
        if not (keep and 'check' in s[1]):sys.exit(1)
sys.exit(1 if bad else 0)
