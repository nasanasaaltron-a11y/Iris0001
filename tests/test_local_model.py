import unittest
from unittest.mock import patch

from backend import local_model


class LocalModelTests(unittest.TestCase):
    def test_training_split_is_disjoint_and_evaluation_is_honest(self):
        train = {text.casefold() for _, text in local_model.TRAINING}
        test = {text.casefold() for _, text in local_model.HELD_OUT}
        self.assertFalse(train & test)
        result = local_model.train_evaluate()
        self.assertEqual(result['evaluation_examples'], len(local_model.HELD_OUT))
        self.assertEqual(result['training_examples'], len(local_model.TRAINING))
        self.assertEqual(result['correct'], result['evaluation_examples'] - len(result['failures']))
        self.assertEqual(result['accuracy'], result['correct'] / result['evaluation_examples'])
        self.assertEqual(result['baseline_accuracy'], result['baseline_correct'] / result['evaluation_examples'])
        self.assertGreaterEqual(result['duration_seconds'], 0)

    def test_routing_is_deterministic_and_unknown_abstains(self):
        self.assertEqual(local_model.predict('review this code diff'), local_model.predict('review this code diff'))
        self.assertEqual(local_model.predict('review this code diff')['category'], 'review')
        self.assertIsNone(local_model.predict('🪐')['category'])
        self.assertIsNone(local_model.predict('kaleidoscope quasar nebula')['category'])

    def test_invalid_or_oversized_input(self):
        for text in (None, '', '  ', 3, 'x' * 5001, 'x\0y'):
            with self.subTest(text=repr(text)[:20]), self.assertRaises(ValueError):
                local_model.predict(text)

    def test_input_never_sent_or_stored(self):
        secret = 'unique user private message xyzzy'
        with patch('socket.socket', side_effect=AssertionError('network forbidden')):
            result = local_model.predict(secret)
            local_model.train_evaluate()
        self.assertNotIn(secret, repr(result))
        self.assertNotIn(secret, repr(local_model.TRAINING))

    def test_unseen_vocabulary_does_not_gain_false_certainty(self):
        result = local_model.predict('review '+ 'unseen ' * 300)
        self.assertIsNone(result['category'])
        self.assertEqual(result['reason'], 'insufficient_evidence')
