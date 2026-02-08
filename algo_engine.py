import re
from dataclasses import dataclass
from typing import Dict

@dataclass
class ViralTweetCandidate:
    text: str
    variant_type: str
    score: float = 0.0
    predicted_features: Dict[str, float] = None

class TextFeatureExtractor:
    def extract(self, text: str) -> Dict[str, float]:
        features = {}
        features['length'] = len(text)
        features['has_question'] = 1.0 if '?' in text else 0.0
        features['is_thread'] = 1.0 if text.startswith("1/") or "🧵" in text or "\n-" in text else 0.0
        features['has_url'] = 1.0 if 'http' in text else 0.0
        features['newline_count'] = text.count('\n')
        
        high_dwell_keywords = ['nasıl', 'neden', 'rehber', 'kanıt', 'gizli', 'teknik', 'hatam', 'bunu', 'şunu']
        features['has_hook_words'] = sum(1 for w in high_dwell_keywords if w in text.lower())
        
        toxic_keywords = ['nefret', 'aptal', 'öldür', 'salak'] 
        features['toxicity_risk'] = sum(1 for w in toxic_keywords if w in text.lower())

        return features

class AntigravityRanker:
    def __init__(self):
        self.weights = {
            'reply_bias': 2.5,
            'retweet_bias': 1.8,
            'read_time': 1.2,
            'penalty_link': -2.0,
            'penalty_toxic': -5.0
        }

    def predict_score(self, text: str):
        extractor = TextFeatureExtractor()
        feats = extractor.extract(text)
        
        base_score = 50.0
        
        if feats['has_question']: base_score += 15 * self.weights['reply_bias']
        if feats['is_thread'] or feats['newline_count'] > 3: base_score += 10 * self.weights['retweet_bias']
        if 50 < feats['length'] < 240: base_score += 10 * self.weights['read_time']
        base_score += feats['has_hook_words'] * 5.0
        if feats['has_url']: base_score += self.weights['penalty_link'] * 10
        base_score -= feats['toxicity_risk'] * 20
        
        final_score = max(0, min(100, base_score))
        return final_score, feats