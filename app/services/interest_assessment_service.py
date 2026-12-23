import json
from copy import deepcopy
from functools import lru_cache
from pathlib import Path
from fastapi import HTTPException

BANK_PATH = Path(__file__).resolve().parents[1] / 'data' / 'assessments' / 'riasec_v2.json'


@lru_cache(maxsize=1)
def _read_bank():
    bank = json.loads(BANK_PATH.read_text(encoding='utf-8'))
    categories = bank['categories']
    if [category['code'] for category in categories] != list('RIASEC'):
        raise ValueError('Invalid RIASEC category order')
    identifiers = []
    for category in categories:
        if len(category['questions']) != 10:
            raise ValueError('Each interest category must contain ten items')
        for index, question in enumerate(category['questions'], 1):
            if question['id'] != f"{category['code']}{index:02}" or question['position'] != index:
                raise ValueError('Invalid question identity or order')
            if not all(question['text'].get(language, '').strip() for language in ('fa', 'en')):
                raise ValueError('Both translations must be present')
            identifiers.append(question['id'])
    if len(set(identifiers)) != bank['question_count'] or bank['question_count'] != 60:
        raise ValueError('Invalid question count')
    return bank


def question_bank():
    # Consumers cannot mutate the versioned source cached by this process.
    return deepcopy(_read_bank())


def evaluate(submission):
    bank = _read_bank()
    if not submission.confirmed:
        raise HTTPException(422, 'Assessment confirmation required')
    if submission.bank_version != bank['version']:
        raise HTTPException(409, 'Assessment version mismatch')
    answers = {answer.question_id: answer.value for answer in submission.answers}
    expected = {question['id'] for category in bank['categories'] for question in category['questions']}
    if len(answers) != 60 or set(answers) != expected:
        raise HTTPException(422, 'Every assessment question requires one answer')
    scores, reviewed = [], []
    for category in bank['categories']:
        score = sum(answers[question['id']] for question in category['questions'])
        scores.append({'category': category['code'], 'title': category['title'], 'score': score, 'minimum': 10, 'maximum': 50})
        for question in category['questions']:
            reviewed.append({'question_id': question['id'], 'category': category['code'], 'text': question['text'], 'value': answers[question['id']]})
    # Equal scores remain tied; no arbitrary three-letter career code is assigned.
    ranking = [{'score': value, 'categories': [score['category'] for score in scores if score['score'] == value]}
               for value in sorted({score['score'] for score in scores if score['score'] > 10}, reverse=True)]
    return {'assessment_id': bank['id'], 'bank_version': bank['version'], 'scoring_method': bank['scoring']['method'],
            'scores': scores, 'ranking': ranking, 'answers': reviewed, 'response_options': bank['response_options'], 'notice': bank['notice'], 'persisted': False}
