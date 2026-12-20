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
        4,1,7,49,2,0,7,0,2,1,7,1,2,2,7,2,2,3,7,3,2,4,7,4,2,5,7,5,1,0,5,0,
        14,8,0,10,0,12,0,17,9,0,1,0,1,0,1,1,1,1,3,1,23,8,1,1,2,1,2,1,2,1,
        2,5,2,29,8,2,10,2,12,2,32,9,2,1,3,1,3,1,3,1,3,5,3,38,8,3,10,3,12,
        3,41,9,3,1,4,1,4,1,4,1,4,1,5,1,5,1,5,0,0,6,0,2,4,6,8,10,0,1,1,0,
        4,5,46,0,15,1,0,0,0,2,22,1,0,0,0,4,24,1,0,0,0,6,33,1,0,0,0,8,42,
        1,0,0,0,10,46,1,0,0,0,12,14,3,2,1,0,13,12,1,0,0,0,14,17,1,0,0,0,
        15,13,1,0,0,0,15,16,1,0,0,0,16,18,1,0,0,0,17,15,1,0,0,0,18,19,5,
        0,0,1,19,1,1,0,0,0,20,23,3,4,2,0,21,23,3,6,3,0,22,20,1,0,0,0,22,
        21,1,0,0,0,23,3,1,0,0,0,24,25,5,1,0,0,25,26,5,4,0,0,26,30,5,5,0,
        0,27,29,3,8,4,0,28,27,1,0,0,0,29,32,1,0,0,0,30,28,1,0,0,0,30,31,
        1,0,0,0,31,5,1,0,0,0,32,30,1,0,0,0,33,34,5,2,0,0,34,35,5,4,0,0,35,
        39,5,5,0,0,36,38,3,8,4,0,37,36,1,0,0,0,38,41,1,0,0,0,39,37,1,0,0,
        0,39,40,1,0,0,0,40,7,1,0,0,0,41,39,1,0,0,0,42,43,5,4,0,0,43,44,5,
        3,0,0,44,45,3,10,5,0,45,9,1,0,0,0,46,47,7,0,0,0,47,11,1,0,0,0,4,
        15,22,30,39
    ]

class VDParser ( Parser ):

    grammarFileName = "VD.g4"

    atn = ATNDeserializer().deserialize(serializedATN())

    decisionsToDFA = [ DFA(ds, i) for i, ds in enumerate(atn.decisionToState) ]

    sharedContextCache = PredictionContextCache()

    literalNames = [ "<INVALID>", "'person'", "'container'", "'='" ]

    symbolicNames = [ "<INVALID>", "<INVALID>", "<INVALID>", "<INVALID>", 
                      "ID", "STRING", "LINE_COMMENT", "WS" ]

    RULE_diagram = 0
    RULE_statement = 1
    RULE_personDecl = 2
    RULE_containerDecl = 3
    RULE_attribute = 4
    RULE_value = 5

    ruleNames =  [ "diagram", "statement", "personDecl", "containerDecl", 
                   "attribute", "value" ]

    EOF = Token.EOF
    T__0=1
    T__1=2
    T__2=3
    ID=4
    STRING=5
    LINE_COMMENT=6
    WS=7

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
            self.state = 15
            self._errHandler.sync(self)
            _la = self._input.LA(1)
            while _la==1 or _la==2:
                self.state = 12
                self.statement()
                self.state = 17
                self._errHandler.sync(self)
                _la = self._input.LA(1)

            self.state = 18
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


        def containerDecl(self):
            return self.getTypedRuleContext(VDParser.ContainerDeclContext,0)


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
            self.state = 22
            self._errHandler.sync(self)
            token = self._input.LA(1)
            if token in [1]:
                self.enterOuterAlt(localctx, 1)
                self.state = 20
                self.personDecl()
                pass
            elif token in [2]:
                self.enterOuterAlt(localctx, 2)
                self.state = 21
                self.containerDecl()
                pass
            else:
                raise NoViableAltException(self)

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
            self.state = 24
            self.match(VDParser.T__0)
            self.state = 25
            self.match(VDParser.ID)
            self.state = 26
            self.match(VDParser.STRING)
            self.state = 30
            self._errHandler.sync(self)
            _la = self._input.LA(1)
            while _la==4:
                self.state = 27
                self.attribute()
                self.state = 32
                self._errHandler.sync(self)
                _la = self._input.LA(1)

        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class ContainerDeclContext(ParserRuleContext):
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
            return VDParser.RULE_containerDecl

        def enterRule(self, listener:ParseTreeListener):
            if hasattr( listener, "enterContainerDecl" ):
                listener.enterContainerDecl(self)

        def exitRule(self, listener:ParseTreeListener):
            if hasattr( listener, "exitContainerDecl" ):
                listener.exitContainerDecl(self)

        def accept(self, visitor:ParseTreeVisitor):
            if hasattr( visitor, "visitContainerDecl" ):
                return visitor.visitContainerDecl(self)
            else:
                return visitor.visitChildren(self)




    def containerDecl(self):

        localctx = VDParser.ContainerDeclContext(self, self._ctx, self.state)
        self.enterRule(localctx, 6, self.RULE_containerDecl)
        self._la = 0 # Token type
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 33
            self.match(VDParser.T__1)
            self.state = 34
            self.match(VDParser.ID)
            self.state = 35
            self.match(VDParser.STRING)
            self.state = 39
            self._errHandler.sync(self)
            _la = self._input.LA(1)
            while _la==4:
                self.state = 36
                self.attribute()
                self.state = 41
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

        def value(self):
            return self.getTypedRuleContext(VDParser.ValueContext,0)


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
        self.enterRule(localctx, 8, self.RULE_attribute)
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 42
            self.match(VDParser.ID)
            self.state = 43
            self.match(VDParser.T__2)
            self.state = 44
            self.value()
        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class ValueContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def STRING(self):
            return self.getToken(VDParser.STRING, 0)

        def ID(self):
            return self.getToken(VDParser.ID, 0)

        def getRuleIndex(self):
            return VDParser.RULE_value

        def enterRule(self, listener:ParseTreeListener):
            if hasattr( listener, "enterValue" ):
                listener.enterValue(self)

        def exitRule(self, listener:ParseTreeListener):
            if hasattr( listener, "exitValue" ):
                listener.exitValue(self)

        def accept(self, visitor:ParseTreeVisitor):
            if hasattr( visitor, "visitValue" ):
                return visitor.visitValue(self)
            else:
                return visitor.visitChildren(self)




    def value(self):

        localctx = VDParser.ValueContext(self, self._ctx, self.state)
        self.enterRule(localctx, 10, self.RULE_value)
        self._la = 0 # Token type
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 46
            _la = self._input.LA(1)
            if not(_la==4 or _la==5):
                self._errHandler.recoverInline(self)
            else:
                self._errHandler.reportMatch(self)
                self.consume()
        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx





