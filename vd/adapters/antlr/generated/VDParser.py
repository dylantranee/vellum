# Generated from VD.g4 by ANTLR 4.13.2
# encoding: utf-8
from antlr4 import *
from io import StringIO
import sys
if sys.version_info[1] > 5:
	from typing import TextIO
else:
	from typing.io import TextIO

def serializedATN():
    return [
        4,1,6,32,2,0,7,0,2,1,7,1,2,2,7,2,2,3,7,3,1,0,5,0,10,8,0,10,0,12,
        0,13,9,0,1,0,1,0,1,1,1,1,1,2,1,2,1,2,1,2,5,2,23,8,2,10,2,12,2,26,
        9,2,1,3,1,3,1,3,1,3,1,3,0,0,4,0,2,4,6,0,0,29,0,11,1,0,0,0,2,16,1,
        0,0,0,4,18,1,0,0,0,6,27,1,0,0,0,8,10,3,2,1,0,9,8,1,0,0,0,10,13,1,
        0,0,0,11,9,1,0,0,0,11,12,1,0,0,0,12,14,1,0,0,0,13,11,1,0,0,0,14,
        15,5,0,0,1,15,1,1,0,0,0,16,17,3,4,2,0,17,3,1,0,0,0,18,19,5,1,0,0,
        19,20,5,3,0,0,20,24,5,4,0,0,21,23,3,6,3,0,22,21,1,0,0,0,23,26,1,
        0,0,0,24,22,1,0,0,0,24,25,1,0,0,0,25,5,1,0,0,0,26,24,1,0,0,0,27,
        28,5,3,0,0,28,29,5,2,0,0,29,30,5,4,0,0,30,7,1,0,0,0,2,11,24
    ]

class VDParser ( Parser ):

    grammarFileName = "VD.g4"

    atn = ATNDeserializer().deserialize(serializedATN())

    decisionsToDFA = [ DFA(ds, i) for i, ds in enumerate(atn.decisionToState) ]

    sharedContextCache = PredictionContextCache()

    literalNames = [ "<INVALID>", "'person'", "'='" ]

    symbolicNames = [ "<INVALID>", "<INVALID>", "<INVALID>", "ID", "STRING", 
                      "LINE_COMMENT", "WS" ]

    RULE_diagram = 0
    RULE_statement = 1
    RULE_personDecl = 2
    RULE_attribute = 3

    ruleNames =  [ "diagram", "statement", "personDecl", "attribute" ]

    EOF = Token.EOF
    T__0=1
    T__1=2
    ID=3
    STRING=4
    LINE_COMMENT=5
    WS=6

    def __init__(self, input:TokenStream, output:TextIO = sys.stdout):
        super().__init__(input, output)
        self.checkVersion("4.13.2")
        self._interp = ParserATNSimulator(self, self.atn, self.decisionsToDFA, self.sharedContextCache)
        self._predicates = None




    class DiagramContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def EOF(self):
            return self.getToken(VDParser.EOF, 0)

        def statement(self, i:int=None):
            if i is None:
                return self.getTypedRuleContexts(VDParser.StatementContext)
            else:
                return self.getTypedRuleContext(VDParser.StatementContext,i)


        def getRuleIndex(self):
            return VDParser.RULE_diagram

        def enterRule(self, listener:ParseTreeListener):
            if hasattr( listener, "enterDiagram" ):
                listener.enterDiagram(self)

        def exitRule(self, listener:ParseTreeListener):
            if hasattr( listener, "exitDiagram" ):
                listener.exitDiagram(self)

        def accept(self, visitor:ParseTreeVisitor):
            if hasattr( visitor, "visitDiagram" ):
                return visitor.visitDiagram(self)
            else:
                return visitor.visitChildren(self)




    def diagram(self):

        localctx = VDParser.DiagramContext(self, self._ctx, self.state)
        self.enterRule(localctx, 0, self.RULE_diagram)
        self._la = 0 # Token type
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 11
            self._errHandler.sync(self)
            _la = self._input.LA(1)
            while _la==1:
                self.state = 8
                self.statement()
                self.state = 13
                self._errHandler.sync(self)
                _la = self._input.LA(1)

            self.state = 14
            self.match(VDParser.EOF)
        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class StatementContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def personDecl(self):
            return self.getTypedRuleContext(VDParser.PersonDeclContext,0)


        def getRuleIndex(self):
            return VDParser.RULE_statement

        def enterRule(self, listener:ParseTreeListener):
            if hasattr( listener, "enterStatement" ):
                listener.enterStatement(self)

        def exitRule(self, listener:ParseTreeListener):
            if hasattr( listener, "exitStatement" ):
                listener.exitStatement(self)

        def accept(self, visitor:ParseTreeVisitor):
            if hasattr( visitor, "visitStatement" ):
                return visitor.visitStatement(self)
            else:
                return visitor.visitChildren(self)




    def statement(self):

        localctx = VDParser.StatementContext(self, self._ctx, self.state)
        self.enterRule(localctx, 2, self.RULE_statement)
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 16
            self.personDecl()
        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class PersonDeclContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def ID(self):
            return self.getToken(VDParser.ID, 0)

        def STRING(self):
            return self.getToken(VDParser.STRING, 0)

        def attribute(self, i:int=None):
            if i is None:
                return self.getTypedRuleContexts(VDParser.AttributeContext)
            else:
                return self.getTypedRuleContext(VDParser.AttributeContext,i)


        def getRuleIndex(self):
            return VDParser.RULE_personDecl

        def enterRule(self, listener:ParseTreeListener):
            if hasattr( listener, "enterPersonDecl" ):
                listener.enterPersonDecl(self)

        def exitRule(self, listener:ParseTreeListener):
            if hasattr( listener, "exitPersonDecl" ):
                listener.exitPersonDecl(self)

        def accept(self, visitor:ParseTreeVisitor):
            if hasattr( visitor, "visitPersonDecl" ):
                return visitor.visitPersonDecl(self)
            else:
                return visitor.visitChildren(self)




    def personDecl(self):

        localctx = VDParser.PersonDeclContext(self, self._ctx, self.state)
        self.enterRule(localctx, 4, self.RULE_personDecl)
        self._la = 0 # Token type
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 18
            self.match(VDParser.T__0)
            self.state = 19
            self.match(VDParser.ID)
            self.state = 20
            self.match(VDParser.STRING)
            self.state = 24
            self._errHandler.sync(self)
            _la = self._input.LA(1)
            while _la==3:
                self.state = 21
                self.attribute()
                self.state = 26
                self._errHandler.sync(self)
                _la = self._input.LA(1)

        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class AttributeContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def ID(self):
            return self.getToken(VDParser.ID, 0)

        def STRING(self):
            return self.getToken(VDParser.STRING, 0)

        def getRuleIndex(self):
            return VDParser.RULE_attribute

        def enterRule(self, listener:ParseTreeListener):
            if hasattr( listener, "enterAttribute" ):
                listener.enterAttribute(self)

        def exitRule(self, listener:ParseTreeListener):
            if hasattr( listener, "exitAttribute" ):
                listener.exitAttribute(self)

        def accept(self, visitor:ParseTreeVisitor):
            if hasattr( visitor, "visitAttribute" ):
                return visitor.visitAttribute(self)
            else:
                return visitor.visitChildren(self)




    def attribute(self):

        localctx = VDParser.AttributeContext(self, self._ctx, self.state)
        self.enterRule(localctx, 6, self.RULE_attribute)
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 27
            self.match(VDParser.ID)
            self.state = 28
            self.match(VDParser.T__1)
            self.state = 29
            self.match(VDParser.STRING)
        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx





