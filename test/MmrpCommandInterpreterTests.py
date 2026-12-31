from unittest.mock import Mock, patch

from MakaTests import TestCase
from maka.command.CommandInterpreterError import CommandInterpreterError
from maka.data.Document import Document
from maka.mmrp import MmrpCommandInterpreter101 as mmrp
from maka.mmrp.MmrpDocumentFormat101 import MmrpDocumentFormat101
from maka.ui.MainWindow import MainWindow


class MmrpCommandInterpreterTests(TestCase):

    def setUp(self):
        self.doc = Document(documentFormat=MmrpDocumentFormat101())
        self.window = Mock(spec=MainWindow)
        self.window._obsList = Mock()

    @patch('maka.ui.MainWindow.QMessageBox.critical')
    def testBadFieldNames(self, critical):
        commands = [
            mmrp._ndt('first text', mmrp.Comment),
            mmrp._ndt('c bobo', mmrp.Comment),
            mmrp._ndt('d unknown', mmrp.Comment),
            mmrp._ndt('last text', mmrp.Comment)
        ]
        with patch.object(mmrp, '_commandClasses', commands):
            MainWindow._setDocument(self.window, self.doc)

        interpreter = self.window._commandInterpreter
        for name in ('first', 'last'):
            self.assertEqual(interpreter.interpretCommand(name + ' test').text, 'test')
        with self.assertRaisesRegex(CommandInterpreterError, 'Unrecognized command'):
            interpreter.interpretCommand('c test')

        critical.assert_called_once()
        message = critical.call_args.args[2]
        self.assertIn('bobo', message)
        self.assertIn('unknown', message)

    @patch('maka.ui.MainWindow.QMessageBox.critical')
    def testValidCommands(self, critical):
        MainWindow._setDocument(self.window, self.doc)
        critical.assert_not_called()
        self.assertEqual(self.window._commandInterpreter.interpretCommand('c ok').text, 'ok')

    def testUnexpectedError(self):
        with patch.object(mmrp, '_commandClasses', [Mock(side_effect=RuntimeError)]):
            with self.assertRaises(RuntimeError):
                mmrp.MmrpCommandInterpreter101(self.doc)
