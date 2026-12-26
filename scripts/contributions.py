#!/usr/bin/env python3
"""Writes assets/data/contributions.json from GitHub's contribution calendar.
Needs the gh command, signed in or with GH_TOKEN set. Run: python3 scripts/contributions.py"""
import json, pathlib, subprocess

LOGIN = 'dannydubinko'
QUERY = '''query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{
totalContributions weeks{contributionDays{date contributionCount contributionLevel}}}}}}'''
LEVELS = ['NONE', 'FIRST_QUARTILE', 'SECOND_QUARTILE', 'THIRD_QUARTILE', 'FOURTH_QUARTILE']

answer = subprocess.run(['gh', 'api', 'graphql', '-f', f'query={QUERY}', '-f', f'login={LOGIN}'],
                        check=True, capture_output=True, text=True).stdout
calendar = json.loads(answer)['data']['user']['contributionsCollection']['contributionCalendar']
days = [[d['date'], d['contributionCount'], LEVELS.index(d['contributionLevel'])]
        for week in calendar['weeks'] for d in week['contributionDays']]
out = pathlib.Path(__file__).resolve().parent.parent / 'assets' / 'data' / 'contributions.json'
# GitHub only answers for the last year, so days saved earlier are kept
saved = {d[0]: d for d in json.loads(out.read_text())['days']} if out.exists() else {}
saved.update({d[0]: d for d in days})
out.write_text(json.dumps({'total': calendar['totalContributions'], 'days': sorted(saved.values())}, separators=(',', ':')) + '\n')
print(calendar['totalContributions'], 'contributions,', len(days), 'days')
