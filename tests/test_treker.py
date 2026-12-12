import json
import os
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import treker  # noqa: E402


class PasswordTests(unittest.TestCase):
    def test_hash_and_verify(self):
        stored = treker.hash_password('secret')
        self.assertNotIn('secret', stored)
        self.assertTrue(treker.verify_password('secret', stored))
        self.assertFalse(treker.verify_password('wrong', stored))

    def test_same_password_different_hashes(self):
        self.assertNotEqual(
            treker.hash_password('a'), treker.hash_password('a')
        )

    def test_verify_broken_hash(self):
        self.assertFalse(treker.verify_password('a', 'garbage'))


class AppTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = os.path.join(self.tmp.name, 'data.json')
        self.app = treker.PyMonday(self.path)

    def register(self, email='a@b.c', name='A', password='pw'):
        with mock.patch('builtins.input', side_effect=[email, name]), \
                mock.patch('treker.getpass', return_value=password):
            self.app.register_user()

    def test_register_stores_hash_not_password(self):
        self.register()
        user = self.app.users['a@b.c']
        self.assertNotIn('password', user)
        with open(self.path, encoding='utf-8') as f:
            self.assertNotIn('"pw"', f.read())

    def test_login_success_and_failure(self):
        self.register()
        with mock.patch('builtins.input', return_value='a@b.c'), \
                mock.patch('treker.getpass', return_value='pw'):
            self.assertTrue(self.app.login())
        with mock.patch('builtins.input', return_value='a@b.c'), \
                mock.patch('treker.getpass', return_value='bad'):
            self.assertFalse(self.app.login())

    def test_legacy_plaintext_password_is_migrated(self):
        self.app.users['old@x.y'] = {'name': 'Old', 'password': 'pw'}
        self.assertTrue(self.app.check_credentials('old@x.y', 'pw'))
        self.assertNotIn('password', self.app.users['old@x.y'])
        self.assertIn('password_hash', self.app.users['old@x.y'])

    def test_create_board_requires_login(self):
        self.app.create_board()
        self.assertEqual(self.app.boards, {})

    def test_create_board_and_persist(self):
        self.app.current_user = 'a@b.c'
        with mock.patch('builtins.input', return_value='Проект'):
            self.app.create_board()
        self.assertIn('board_1', self.app.boards)
        again = treker.PyMonday(self.path)
        self.assertEqual(again.boards['board_1']['name'], 'Проект')

    def test_board_ids_do_not_collide_after_delete(self):
        boards = {'board_1': {}, 'board_3': {}}
        self.assertEqual(treker.PyMonday._next_id('board', boards), 'board_4')
        self.assertEqual(treker.PyMonday._next_id('item', {}), 'item_1')

    def test_broken_data_file_does_not_crash(self):
        with open(self.path, 'w', encoding='utf-8') as f:
            f.write('{not json')
        app = treker.PyMonday(self.path)
        self.assertEqual(app.users, {})

    def test_save_is_valid_json(self):
        self.app.save_data()
        with open(self.path, encoding='utf-8') as f:
            self.assertEqual(json.load(f), {'users': {}, 'boards': {}})


if __name__ == '__main__':
    unittest.main()
