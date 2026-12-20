# Generated from VD.g4 by ANTLR 4.13.2
from antlr4 import *
from io import StringIO
import sys
if sys.version_info[1] > 5:
    from typing import TextIO
else:
    from typing.io import TextIO


def serializedATN():
    return [
        4,0,6,58,6,-1,2,0,7,0,2,1,7,1,2,2,7,2,2,3,7,3,2,4,7,4,2,5,7,5,1,
        0,1,0,1,0,1,0,1,0,1,0,1,0,1,1,1,1,1,2,1,2,5,2,25,8,2,10,2,12,2,28,
        9,2,1,3,1,3,1,3,1,3,5,3,34,8,3,10,3,12,3,37,9,3,1,3,1,3,1,4,1,4,
        1,4,1,4,5,4,45,8,4,10,4,12,4,48,9,4,1,4,1,4,1,5,4,5,53,8,5,11,5,
        12,5,54,1,5,1,5,0,0,6,1,1,3,2,5,3,7,4,9,5,11,6,1,0,5,3,0,65,90,95,
        95,97,122,4,0,48,57,65,90,95,95,97,122,4,0,10,10,13,13,34,34,92,
        92,2,0,10,10,13,13,3,0,9,10,13,13,32,32,62,0,1,1,0,0,0,0,3,1,0,0,
        0,0,5,1,0,0,0,0,7,1,0,0,0,0,9,1,0,0,0,0,11,1,0,0,0,1,13,1,0,0,0,
        3,20,1,0,0,0,5,22,1,0,0,0,7,29,1,0,0,0,9,40,1,0,0,0,11,52,1,0,0,
        0,13,14,5,112,0,0,14,15,5,101,0,0,15,16,5,114,0,0,16,17,5,115,0,
        0,17,18,5,111,0,0,18,19,5,110,0,0,19,2,1,0,0,0,20,21,5,61,0,0,21,
        4,1,0,0,0,22,26,7,0,0,0,23,25,7,1,0,0,24,23,1,0,0,0,25,28,1,0,0,
        0,26,24,1,0,0,0,26,27,1,0,0,0,27,6,1,0,0,0,28,26,1,0,0,0,29,35,5,
        34,0,0,30,34,8,2,0,0,31,32,5,92,0,0,32,34,9,0,0,0,33,30,1,0,0,0,
        33,31,1,0,0,0,34,37,1,0,0,0,35,33,1,0,0,0,35,36,1,0,0,0,36,38,1,
        0,0,0,37,35,1,0,0,0,38,39,5,34,0,0,39,8,1,0,0,0,40,41,5,47,0,0,41,
        42,5,47,0,0,42,46,1,0,0,0,43,45,8,3,0,0,44,43,1,0,0,0,45,48,1,0,
        0,0,46,44,1,0,0,0,46,47,1,0,0,0,47,49,1,0,0,0,48,46,1,0,0,0,49,50,
        6,4,0,0,50,10,1,0,0,0,51,53,7,4,0,0,52,51,1,0,0,0,53,54,1,0,0,0,
        54,52,1,0,0,0,54,55,1,0,0,0,55,56,1,0,0,0,56,57,6,5,0,0,57,12,1,
        0,0,0,6,0,26,33,35,46,54,1,6,0,0
    ]

class VDLexer(Lexer):

    atn = ATNDeserializer().deserialize(serializedATN())

    decisionsToDFA = [ DFA(ds, i) for i, ds in enumerate(atn.decisionToState) ]

    T__0 = 1
    T__1 = 2
    ID = 3
    STRING = 4
    LINE_COMMENT = 5
    WS = 6

    channelNames = [ u"DEFAULT_TOKEN_CHANNEL", u"HIDDEN" ]

    modeNames = [ "DEFAULT_MODE" ]

    literalNames = [ "<INVALID>",
            "'person'", "'='" ]

    symbolicNames = [ "<INVALID>",
            "ID", "STRING", "LINE_COMMENT", "WS" ]

    ruleNames = [ "T__0", "T__1", "ID", "STRING", "LINE_COMMENT", "WS" ]

    grammarFileName = "VD.g4"

    def __init__(self, input=None, output:TextIO = sys.stdout):
        super().__init__(input, output)
        self.checkVersion("4.13.2")
        self._interp = LexerATNSimulator(self, self.atn, self.decisionsToDFA, PredictionContextCache())
        self._actions = None
        self._predicates = None


