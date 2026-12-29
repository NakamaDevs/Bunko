"""K1-AC11: the mise guide tells how to recover after a computer restart (NAK-1407)."""

from pathlib import Path
import re
import unittest


GUIDE = Path(__file__).resolve().parents[1] / 'docs/mise-installation.md'
HEADING = '## Recover after a computer restart'


class RestartRecoveryGuideTests(unittest.TestCase):
    def setUp(self):
        self.guide = GUIDE.read_text(encoding='utf-8')

    def section(self):
        self.assertIn(HEADING + '\n', self.guide)
        return self.guide.split(HEADING + '\n', 1)[1].split('\n## ', 1)[0]

    def test_steps_are_stop_back_up_start_check(self):
        section = self.section()
        steps = ['bunko stop --config', 'lsof /absolute', 'cp -Rp', 'bunko start --config', '/api/health']
        for step in steps:
            self.assertIn(step, section)
        positions = [section.index(step) for step in steps]
        self.assertEqual(positions, sorted(positions))

    def test_marker_and_status_do_not_prove_health(self):
        section = ' '.join(self.section().split())
        self.assertIn('`active.json` does not prove that Bunko runs', section)
        self.assertIn('Exit code 0 of `status` does not prove health', section)

    def test_second_stop_does_not_prove_that_the_database_is_free(self):
        section = ' '.join(self.section().split())
        self.assertIn('Do not trust a second `stop`', section)
        self.assertIn('Do not copy or start before the database is free', section)
        cli = (GUIDE.parents[1] / 'bunko_app/cli.py').read_text(encoding='utf-8')
        for message in ('The notes service did not release its database in 20 seconds.',
                        'No Bunko runtime is recorded for this workspace.'):
            self.assertIn(message, section)
            self.assertIn(message, cli)

    def test_guide_has_no_personal_path(self):
        self.assertIsNone(re.search(r'/(?:Users|home)/\w', self.guide))


if __name__ == '__main__':
    unittest.main()
