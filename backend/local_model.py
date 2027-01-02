"""Small, offline, synthetic intent classifier. Output is a suggestion, never authority."""
from collections import Counter
from functools import lru_cache
import math
import time
import unicodedata

# Handwritten synthetic examples, not private user messages.
TRAINING = (
    ('mail', 'summarize gmail inbox messages'),
    ('mail', 'draft reply to email thread'),
    ('mail', 'organize email labels and inbox'),
    ('mail', 'write a mail reply'),
    ('mail', 'gmail sandesh ka jawab taiyar karo'),
    ('mail', 'summarize received email messages'),
    ('mail', 'ईमेल के संदेश का जवाब लिखो'),
    ('project', 'create project tasks and milestones'),
    ('project', 'organize project plan and priorities'),
    ('project', 'show unfinished project tasks'),
    ('project', 'resume project checkpoint and progress'),
    ('project', 'project ka kaam aur yojana batao'),
    ('project', 'update task status in project'),
    ('project', 'प्रोजेक्ट के काम और कार्य सूची दिखाओ'),
    ('development', 'implement backend api endpoint'),
    ('development', 'build frontend component code'),
    ('development', 'develop original game prototype'),
    ('development', 'implement database schema and api'),
    ('development', 'application ka code banao'),
    ('development', 'create frontend and backend application'),
    ('development', 'वेबसाइट और एप्लीकेशन का कोड बनाओ'),
    ('review', 'review code diff for bugs'),
    ('review', 'inspect source code changes for defects'),
    ('review', 'review pull request and report findings'),
    ('review', 'audit code change and explain issue'),
    ('review', 'code review karo aur khami batao'),
    ('review', 'analyze patch and review code'),
    ('review', 'कोड की समीक्षा करो और गलती बताओ'),
    ('design', 'design accessible user interface layout'),
    ('design', 'improve user experience and visual hierarchy'),
    ('design', 'create responsive screen design'),
    ('design', 'design interface colors and typography'),
    ('design', 'screen ka design aur layout banao'),
    ('design', 'review accessibility of interface design'),
    ('design', 'इंटरफेस का डिजाइन और लेआउट बनाओ'),
    ('testing', 'run unit tests and report failure'),
    ('testing', 'debug failing test and reproduce bug'),
    ('testing', 'write regression tests for bug'),
    ('testing', 'test integration and fix error'),
    ('testing', 'test chalao aur error debug karo'),
    ('testing', 'automate test cases and check result'),
    ('testing', 'जांच के लिए टेस्ट चलाओ और गलती ठीक करो'),
    ('voice', 'start voice conversation and microphone'),
    ('voice', 'speak response in hindi voice'),
    ('voice', 'transcribe audio using microphone'),
    ('voice', 'stop voice audio playback'),
    ('voice', 'hindi me awaaz mein baat karo'),
    ('voice', 'enable english speech and voice'),
    ('voice', 'आवाज में बातचीत और माइक्रोफोन चालू करो'),
    ('remote', 'request approval for remote laptop job'),
    ('remote', 'connect authorized remote device'),
    ('remote', 'run approved cloud worker task'),
    ('remote', 'cancel remote execution job'),
    ('remote', 'laptop par remote kaam permission se'),
    ('remote', 'show cloud execution approval'),
    ('remote', 'अनुमति के साथ लैपटॉप पर रिमोट काम करो'),
)

HELD_OUT = (
    ('mail', 'Can you sort my correspondence by sender?'),
    ('mail', 'inbox messages ka reply'),
    ('mail', 'ईमेल संदेश का सार बताओ'),
    ('project', 'Where did we leave the roadmap?'),
    ('project', 'project priorities and milestones'),
    ('project', 'प्रोजेक्ट के कार्य फिर से शुरू करो'),
    ('development', 'Make a web component with a login form'),
    ('development', 'develop game prototype code'),
    ('development', 'वेबसाइट का कोड तैयार करो'),
    ('review', 'Find issues in this patch before merging'),
    ('review', 'review this code diff'),
    ('review', 'कोड समीक्षा में त्रुटियां ढूंढो'),
    ('design', 'Suggest a clearer navigation flow'),
    ('design', 'improve screen user experience'),
    ('design', 'इंटरफेस लेआउट बेहतर बनाओ'),
    ('testing', 'Why did this assertion fail?'),
    ('testing', 'run regression tests'),
    ('testing', 'टेस्ट चलाकर जांच करो'),
    ('voice', 'Let us talk instead of typing'),
    ('voice', 'stop microphone and audio'),
    ('voice', 'आवाज में बातचीत शुरू करो'),
    ('remote', 'Use my computer for the job'),
    ('remote', 'cancel cloud worker job'),
    ('remote', 'अनुमति लेकर लैपटॉप पर रिमोट काम'),
)

MAX_TEXT = 5000


def _tokens(text):
    result, word = [], []
    for char in text.casefold():
        if char.isalnum() or unicodedata.category(char).startswith('M'):
            word.append(char)
        elif word:
            result.append(''.join(word))
            word = []
    if word:
        result.append(''.join(word))
    return result


@lru_cache(maxsize=1)
def _fit():
    documents, words, totals, vocabulary = Counter(), {}, Counter(), set()
    for category, text in TRAINING:
        documents[category] += 1
        counts = words.setdefault(category, Counter())
        tokens = _tokens(text)
        counts.update(tokens)
        totals[category] += len(tokens)
        vocabulary.update(tokens)
    return documents, words, totals, frozenset(vocabulary)


def predict(text):
    """Suggest a category from local training data, with abstention on weak evidence.

    Scores are uncalibrated relative model weights, never permission or assurance.
    The input is neither stored nor included in the return value.
    """
    if not isinstance(text, str) or not text.strip() or len(text) > MAX_TEXT or '\x00' in text:
        raise ValueError('Enter a message of 1 to 5,000 characters without null bytes.')
    tokens = _tokens(text)
    documents, words, totals, vocabulary = _fit()
    known = [token for token in tokens if token in vocabulary]
    coverage = len(known) / len(tokens) if tokens else 0.0
    if len(known) < 2 or coverage < 0.34:
        return {'category': None, 'reason': 'insufficient_evidence', 'known_tokens': len(known),
                'token_count': len(tokens), 'coverage': round(coverage, 3), 'score': None}
    # Multinomial naive Bayes with Laplace smoothing and class priors.
    categories = sorted(documents)
    log_scores = {}
    for category in categories:
        value = math.log(documents[category] / sum(documents.values()))
        for token in known:
            value += math.log((words[category][token] + 1) / (totals[category] + len(vocabulary)))
        log_scores[category] = value
    top = max(log_scores.values())
    weights = {key: math.exp(value - top) for key, value in log_scores.items()}
    ordered = sorted(categories, key=lambda key: (-weights[key], key))
    score = weights[ordered[0]] / sum(weights.values())
    # Ambiguous scores and exact ties should not silently become a routing decision.
    category = ordered[0] if score >= 0.4 and weights[ordered[0]] > weights[ordered[1]] else None
    return {'category': category, 'reason': 'suggestion' if category else 'ambiguous',
            'known_tokens': len(known), 'token_count': len(tokens),
            'coverage': round(coverage, 3), 'score': round(score, 4)}


def train_evaluate():
    """Fit a fresh classifier and evaluate on fixed synthetic held-out examples."""
    start = time.perf_counter()
    _fit.cache_clear()
    documents, _, _, _ = _fit()
    baseline = sorted(documents, key=lambda key: (-documents[key], key))[0]
    failures, correct, baseline_correct = [], 0, 0
    for expected, text in HELD_OUT:
        result = predict(text)
        if result['category'] == expected:
            correct += 1
        else:
            failures.append({'example': text, 'expected': expected, 'predicted': result['category']})
        baseline_correct += baseline == expected
    total = len(HELD_OUT)
    return {'model': 'multinomial_naive_bayes', 'dataset': 'synthetic-v1',
            'training_examples': len(TRAINING), 'evaluation_examples': total,
            'correct': correct, 'accuracy': correct / total,
            'baseline': 'most_frequent_training_class', 'baseline_class': baseline,
            'baseline_correct': baseline_correct, 'baseline_accuracy': baseline_correct / total,
            'failures': failures, 'duration_seconds': time.perf_counter() - start,
            'memory_bytes': None,
            'limitations': 'Synthetic examples only. Scores are uncalibrated. Not evaluated on real user requests, a Hindi corpus, or target hardware.'}
