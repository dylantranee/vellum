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
        4,1,24,123,2,0,7,0,2,1,7,1,2,2,7,2,2,3,7,3,2,4,7,4,2,5,7,5,2,6,7,
        6,2,7,7,7,2,8,7,8,2,9,7,9,2,10,7,10,2,11,7,11,2,12,7,12,2,13,7,13,
        1,0,5,0,30,8,0,10,0,12,0,33,9,0,1,0,1,0,1,1,1,1,1,1,1,1,3,1,41,8,
        1,1,2,1,2,1,2,1,2,5,2,47,8,2,10,2,12,2,50,9,2,1,3,1,3,1,3,1,3,5,
        3,56,8,3,10,3,12,3,59,9,3,1,4,1,4,1,4,1,4,5,4,65,8,4,10,4,12,4,68,
        9,4,1,4,1,4,5,4,72,8,4,10,4,12,4,75,9,4,1,4,3,4,78,8,4,1,5,1,5,1,
        5,1,5,1,5,5,5,85,8,5,10,5,12,5,88,9,5,1,6,1,6,3,6,92,8,6,1,7,1,7,
        1,7,1,7,1,8,1,8,1,9,3,9,101,8,9,1,9,1,9,1,10,1,10,1,10,3,10,108,
        8,10,1,10,1,10,1,10,3,10,113,8,10,1,11,1,11,1,12,1,12,1,13,1,13,
        1,13,1,13,1,13,0,0,14,0,2,4,6,8,10,12,14,16,18,20,22,24,26,0,3,1,
        0,20,22,1,0,8,11,1,0,12,17,122,0,31,1,0,0,0,2,40,1,0,0,0,4,42,1,
        0,0,0,6,51,1,0,0,0,8,60,1,0,0,0,10,79,1,0,0,0,12,91,1,0,0,0,14,93,
        1,0,0,0,16,97,1,0,0,0,18,100,1,0,0,0,20,112,1,0,0,0,22,114,1,0,0,
        0,24,116,1,0,0,0,26,118,1,0,0,0,28,30,3,2,1,0,29,28,1,0,0,0,30,33,
        1,0,0,0,31,29,1,0,0,0,31,32,1,0,0,0,32,34,1,0,0,0,33,31,1,0,0,0,
        34,35,5,0,0,1,35,1,1,0,0,0,36,41,3,4,2,0,37,41,3,6,3,0,38,41,3,8,
        4,0,39,41,3,10,5,0,40,36,1,0,0,0,40,37,1,0,0,0,40,38,1,0,0,0,40,
        39,1,0,0,0,41,3,1,0,0,0,42,43,5,1,0,0,43,44,5,21,0,0,44,48,5,22,
        0,0,45,47,3,12,6,0,46,45,1,0,0,0,47,50,1,0,0,0,48,46,1,0,0,0,48,
        49,1,0,0,0,49,5,1,0,0,0,50,48,1,0,0,0,51,52,5,2,0,0,52,53,5,21,0,
        0,53,57,5,22,0,0,54,56,3,12,6,0,55,54,1,0,0,0,56,59,1,0,0,0,57,55,
        1,0,0,0,57,58,1,0,0,0,58,7,1,0,0,0,59,57,1,0,0,0,60,61,5,3,0,0,61,
        62,5,21,0,0,62,66,5,22,0,0,63,65,3,14,7,0,64,63,1,0,0,0,65,68,1,
        0,0,0,66,64,1,0,0,0,66,67,1,0,0,0,67,77,1,0,0,0,68,66,1,0,0,0,69,
        73,5,4,0,0,70,72,3,6,3,0,71,70,1,0,0,0,72,75,1,0,0,0,73,71,1,0,0,
        0,73,74,1,0,0,0,74,76,1,0,0,0,75,73,1,0,0,0,76,78,5,5,0,0,77,69,
        1,0,0,0,77,78,1,0,0,0,78,9,1,0,0,0,79,80,5,21,0,0,80,81,5,6,0,0,
        81,82,5,21,0,0,82,86,5,22,0,0,83,85,3,14,7,0,84,83,1,0,0,0,85,88,
        1,0,0,0,86,84,1,0,0,0,86,87,1,0,0,0,87,11,1,0,0,0,88,86,1,0,0,0,
        89,92,3,14,7,0,90,92,3,18,9,0,91,89,1,0,0,0,91,90,1,0,0,0,92,13,
        1,0,0,0,93,94,5,21,0,0,94,95,5,7,0,0,95,96,3,16,8,0,96,15,1,0,0,
        0,97,98,7,0,0,0,98,17,1,0,0,0,99,101,5,19,0,0,100,99,1,0,0,0,100,
        101,1,0,0,0,101,102,1,0,0,0,102,103,3,20,10,0,103,19,1,0,0,0,104,
        105,3,22,11,0,105,107,5,21,0,0,106,108,3,26,13,0,107,106,1,0,0,0,
        107,108,1,0,0,0,108,113,1,0,0,0,109,110,3,24,12,0,110,111,5,21,0,
        0,111,113,1,0,0,0,112,104,1,0,0,0,112,109,1,0,0,0,113,21,1,0,0,0,
        114,115,7,1,0,0,115,23,1,0,0,0,116,117,7,2,0,0,117,25,1,0,0,0,118,
        119,5,18,0,0,119,120,5,7,0,0,120,121,5,20,0,0,121,27,1,0,0,0,12,
        31,40,48,57,66,73,77,86,91,100,107,112
    ]

class VDParser ( Parser ):

    grammarFileName = "VD.g4"

    atn = ATNDeserializer().deserialize(serializedATN())

    decisionsToDFA = [ DFA(ds, i) for i, ds in enumerate(atn.decisionToState) ]

    sharedContextCache = PredictionContextCache()

    literalNames = [ "<INVALID>", "'person'", "'container'", "'system'", 
                     "'{'", "'}'", "'->'", "'='", "'right-of'", "'left-of'", 
                     "'above'", "'below'", "'align-left'", "'align-right'", 
                     "'align-center'", "'align-top'", "'align-bottom'", 
                     "'align-middle'", "'gap'" ]

    symbolicNames = [ "<INVALID>", "<INVALID>", "<INVALID>", "<INVALID>", 
                      "<INVALID>", "<INVALID>", "<INVALID>", "<INVALID>", 
                      "<INVALID>", "<INVALID>", "<INVALID>", "<INVALID>", 
                      "<INVALID>", "<INVALID>", "<INVALID>", "<INVALID>", 
                      "<INVALID>", "<INVALID>", "<INVALID>", "AXIS", "NUMBER", 
                      "ID", "STRING", "LINE_COMMENT", "WS" ]

    RULE_diagram = 0
    RULE_statement = 1
    RULE_personDecl = 2
    RULE_containerDecl = 3
    RULE_systemDecl = 4
    RULE_relationshipDecl = 5
    RULE_property = 6
    RULE_attribute = 7
    RULE_value = 8
    RULE_placement = 9
    RULE_relation = 10
    RULE_direction = 11
    RULE_alignment = 12
    RULE_gap = 13

    ruleNames =  [ "diagram", "statement", "personDecl", "containerDecl", 
                   "systemDecl", "relationshipDecl", "property", "attribute", 
                   "value", "placement", "relation", "direction", "alignment", 
                   "gap" ]

    EOF = Token.EOF
    T__0=1
    T__1=2
    T__2=3
    T__3=4
    T__4=5
    T__5=6
    T__6=7
    T__7=8
    T__8=9
    T__9=10
    T__10=11
    T__11=12
    T__12=13
    T__13=14
    T__14=15
    T__15=16
    T__16=17
    T__17=18
    AXIS=19
    NUMBER=20
    ID=21
    STRING=22
    LINE_COMMENT=23
    WS=24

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
            self.state = 31
            self._errHandler.sync(self)
            _la = self._input.LA(1)
            while (((_la) & ~0x3f) == 0 and ((1 << _la) & 2097166) != 0):
                self.state = 28
                self.statement()
                self.state = 33
                self._errHandler.sync(self)
                _la = self._input.LA(1)

            self.state = 34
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


        def systemDecl(self):
            return self.getTypedRuleContext(VDParser.SystemDeclContext,0)


        def relationshipDecl(self):
            return self.getTypedRuleContext(VDParser.RelationshipDeclContext,0)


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
            self.state = 40
            self._errHandler.sync(self)
            token = self._input.LA(1)
            if token in [1]:
                self.enterOuterAlt(localctx, 1)
                self.state = 36
                self.personDecl()
                pass
            elif token in [2]:
                self.enterOuterAlt(localctx, 2)
                self.state = 37
                self.containerDecl()
                pass
            elif token in [3]:
                self.enterOuterAlt(localctx, 3)
                self.state = 38
                self.systemDecl()
                pass
            elif token in [21]:
                self.enterOuterAlt(localctx, 4)
                self.state = 39
                self.relationshipDecl()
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

        def property_(self, i:int=None):
            if i is None:
                return self.getTypedRuleContexts(VDParser.PropertyContext)
            else:
                return self.getTypedRuleContext(VDParser.PropertyContext,i)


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
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 42
            self.match(VDParser.T__0)
            self.state = 43
            self.match(VDParser.ID)
            self.state = 44
            self.match(VDParser.STRING)
            self.state = 48
            self._errHandler.sync(self)
            _alt = self._interp.adaptivePredict(self._input,2,self._ctx)
            while _alt!=2 and _alt!=ATN.INVALID_ALT_NUMBER:
                if _alt==1:
                    self.state = 45
                    self.property_() 
                self.state = 50
                self._errHandler.sync(self)
                _alt = self._interp.adaptivePredict(self._input,2,self._ctx)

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

        def property_(self, i:int=None):
            if i is None:
                return self.getTypedRuleContexts(VDParser.PropertyContext)
            else:
                return self.getTypedRuleContext(VDParser.PropertyContext,i)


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
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 51
            self.match(VDParser.T__1)
            self.state = 52
            self.match(VDParser.ID)
            self.state = 53
            self.match(VDParser.STRING)
            self.state = 57
            self._errHandler.sync(self)
            _alt = self._interp.adaptivePredict(self._input,3,self._ctx)
            while _alt!=2 and _alt!=ATN.INVALID_ALT_NUMBER:
                if _alt==1:
                    self.state = 54
                    self.property_() 
                self.state = 59
                self._errHandler.sync(self)
                _alt = self._interp.adaptivePredict(self._input,3,self._ctx)

        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class SystemDeclContext(ParserRuleContext):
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


        def containerDecl(self, i:int=None):
            if i is None:
                return self.getTypedRuleContexts(VDParser.ContainerDeclContext)
            else:
                return self.getTypedRuleContext(VDParser.ContainerDeclContext,i)


        def getRuleIndex(self):
            return VDParser.RULE_systemDecl

        def enterRule(self, listener:ParseTreeListener):
            if hasattr( listener, "enterSystemDecl" ):
                listener.enterSystemDecl(self)

        def exitRule(self, listener:ParseTreeListener):
            if hasattr( listener, "exitSystemDecl" ):
                listener.exitSystemDecl(self)

        def accept(self, visitor:ParseTreeVisitor):
            if hasattr( visitor, "visitSystemDecl" ):
                return visitor.visitSystemDecl(self)
            else:
                return visitor.visitChildren(self)




    def systemDecl(self):

        localctx = VDParser.SystemDeclContext(self, self._ctx, self.state)
        self.enterRule(localctx, 8, self.RULE_systemDecl)
        self._la = 0 # Token type
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 60
            self.match(VDParser.T__2)
            self.state = 61
            self.match(VDParser.ID)
            self.state = 62
            self.match(VDParser.STRING)
            self.state = 66
            self._errHandler.sync(self)
            _alt = self._interp.adaptivePredict(self._input,4,self._ctx)
            while _alt!=2 and _alt!=ATN.INVALID_ALT_NUMBER:
                if _alt==1:
                    self.state = 63
                    self.attribute() 
                self.state = 68
                self._errHandler.sync(self)
                _alt = self._interp.adaptivePredict(self._input,4,self._ctx)

            self.state = 77
            self._errHandler.sync(self)
            _la = self._input.LA(1)
            if _la==4:
                self.state = 69
                self.match(VDParser.T__3)
                self.state = 73
                self._errHandler.sync(self)
                _la = self._input.LA(1)
                while _la==2:
                    self.state = 70
                    self.containerDecl()
                    self.state = 75
                    self._errHandler.sync(self)
                    _la = self._input.LA(1)

                self.state = 76
                self.match(VDParser.T__4)


        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class RelationshipDeclContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser
            self.source = None # Token
            self.target = None # Token

        def STRING(self):
            return self.getToken(VDParser.STRING, 0)

        def ID(self, i:int=None):
            if i is None:
                return self.getTokens(VDParser.ID)
            else:
                return self.getToken(VDParser.ID, i)

        def attribute(self, i:int=None):
            if i is None:
                return self.getTypedRuleContexts(VDParser.AttributeContext)
            else:
                return self.getTypedRuleContext(VDParser.AttributeContext,i)


        def getRuleIndex(self):
            return VDParser.RULE_relationshipDecl

        def enterRule(self, listener:ParseTreeListener):
            if hasattr( listener, "enterRelationshipDecl" ):
                listener.enterRelationshipDecl(self)

        def exitRule(self, listener:ParseTreeListener):
            if hasattr( listener, "exitRelationshipDecl" ):
                listener.exitRelationshipDecl(self)

        def accept(self, visitor:ParseTreeVisitor):
            if hasattr( visitor, "visitRelationshipDecl" ):
                return visitor.visitRelationshipDecl(self)
            else:
                return visitor.visitChildren(self)




    def relationshipDecl(self):

        localctx = VDParser.RelationshipDeclContext(self, self._ctx, self.state)
        self.enterRule(localctx, 10, self.RULE_relationshipDecl)
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 79
            localctx.source = self.match(VDParser.ID)
            self.state = 80
            self.match(VDParser.T__5)
            self.state = 81
            localctx.target = self.match(VDParser.ID)
            self.state = 82
            self.match(VDParser.STRING)
            self.state = 86
            self._errHandler.sync(self)
            _alt = self._interp.adaptivePredict(self._input,7,self._ctx)
            while _alt!=2 and _alt!=ATN.INVALID_ALT_NUMBER:
                if _alt==1:
                    self.state = 83
                    self.attribute() 
                self.state = 88
                self._errHandler.sync(self)
                _alt = self._interp.adaptivePredict(self._input,7,self._ctx)

        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class PropertyContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def attribute(self):
            return self.getTypedRuleContext(VDParser.AttributeContext,0)


        def placement(self):
            return self.getTypedRuleContext(VDParser.PlacementContext,0)


        def getRuleIndex(self):
            return VDParser.RULE_property

        def enterRule(self, listener:ParseTreeListener):
            if hasattr( listener, "enterProperty" ):
                listener.enterProperty(self)

        def exitRule(self, listener:ParseTreeListener):
            if hasattr( listener, "exitProperty" ):
                listener.exitProperty(self)

        def accept(self, visitor:ParseTreeVisitor):
            if hasattr( visitor, "visitProperty" ):
                return visitor.visitProperty(self)
            else:
                return visitor.visitChildren(self)




    def property_(self):

        localctx = VDParser.PropertyContext(self, self._ctx, self.state)
        self.enterRule(localctx, 12, self.RULE_property)
        try:
            self.state = 91
            self._errHandler.sync(self)
            token = self._input.LA(1)
            if token in [21]:
                self.enterOuterAlt(localctx, 1)
                self.state = 89
                self.attribute()
                pass
            elif token in [8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 19]:
                self.enterOuterAlt(localctx, 2)
                self.state = 90
                self.placement()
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
        self.enterRule(localctx, 14, self.RULE_attribute)
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 93
            self.match(VDParser.ID)
            self.state = 94
            self.match(VDParser.T__6)
            self.state = 95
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

        def NUMBER(self):
            return self.getToken(VDParser.NUMBER, 0)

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
        self.enterRule(localctx, 16, self.RULE_value)
        self._la = 0 # Token type
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 97
            _la = self._input.LA(1)
            if not((((_la) & ~0x3f) == 0 and ((1 << _la) & 7340032) != 0)):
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


    class PlacementContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def relation(self):
            return self.getTypedRuleContext(VDParser.RelationContext,0)


        def AXIS(self):
            return self.getToken(VDParser.AXIS, 0)

        def getRuleIndex(self):
            return VDParser.RULE_placement

        def enterRule(self, listener:ParseTreeListener):
            if hasattr( listener, "enterPlacement" ):
                listener.enterPlacement(self)

        def exitRule(self, listener:ParseTreeListener):
            if hasattr( listener, "exitPlacement" ):
                listener.exitPlacement(self)

        def accept(self, visitor:ParseTreeVisitor):
            if hasattr( visitor, "visitPlacement" ):
                return visitor.visitPlacement(self)
            else:
                return visitor.visitChildren(self)




    def placement(self):

        localctx = VDParser.PlacementContext(self, self._ctx, self.state)
        self.enterRule(localctx, 18, self.RULE_placement)
        self._la = 0 # Token type
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 100
            self._errHandler.sync(self)
            _la = self._input.LA(1)
            if _la==19:
                self.state = 99
                self.match(VDParser.AXIS)


            self.state = 102
            self.relation()
        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class RelationContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def direction(self):
            return self.getTypedRuleContext(VDParser.DirectionContext,0)


        def ID(self):
            return self.getToken(VDParser.ID, 0)

        def gap(self):
            return self.getTypedRuleContext(VDParser.GapContext,0)


        def alignment(self):
            return self.getTypedRuleContext(VDParser.AlignmentContext,0)


        def getRuleIndex(self):
            return VDParser.RULE_relation

        def enterRule(self, listener:ParseTreeListener):
            if hasattr( listener, "enterRelation" ):
                listener.enterRelation(self)

        def exitRule(self, listener:ParseTreeListener):
            if hasattr( listener, "exitRelation" ):
                listener.exitRelation(self)

        def accept(self, visitor:ParseTreeVisitor):
            if hasattr( visitor, "visitRelation" ):
                return visitor.visitRelation(self)
            else:
                return visitor.visitChildren(self)




    def relation(self):

        localctx = VDParser.RelationContext(self, self._ctx, self.state)
        self.enterRule(localctx, 20, self.RULE_relation)
        self._la = 0 # Token type
        try:
            self.state = 112
            self._errHandler.sync(self)
            token = self._input.LA(1)
            if token in [8, 9, 10, 11]:
                self.enterOuterAlt(localctx, 1)
                self.state = 104
                self.direction()
                self.state = 105
                self.match(VDParser.ID)
                self.state = 107
                self._errHandler.sync(self)
                _la = self._input.LA(1)
                if _la==18:
                    self.state = 106
                    self.gap()


                pass
            elif token in [12, 13, 14, 15, 16, 17]:
                self.enterOuterAlt(localctx, 2)
                self.state = 109
                self.alignment()
                self.state = 110
                self.match(VDParser.ID)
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


    class DirectionContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser


        def getRuleIndex(self):
            return VDParser.RULE_direction

        def enterRule(self, listener:ParseTreeListener):
            if hasattr( listener, "enterDirection" ):
                listener.enterDirection(self)

        def exitRule(self, listener:ParseTreeListener):
            if hasattr( listener, "exitDirection" ):
                listener.exitDirection(self)

        def accept(self, visitor:ParseTreeVisitor):
            if hasattr( visitor, "visitDirection" ):
                return visitor.visitDirection(self)
            else:
                return visitor.visitChildren(self)




    def direction(self):

        localctx = VDParser.DirectionContext(self, self._ctx, self.state)
        self.enterRule(localctx, 22, self.RULE_direction)
        self._la = 0 # Token type
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 114
            _la = self._input.LA(1)
            if not((((_la) & ~0x3f) == 0 and ((1 << _la) & 3840) != 0)):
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


    class AlignmentContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser


        def getRuleIndex(self):
            return VDParser.RULE_alignment

        def enterRule(self, listener:ParseTreeListener):
            if hasattr( listener, "enterAlignment" ):
                listener.enterAlignment(self)

        def exitRule(self, listener:ParseTreeListener):
            if hasattr( listener, "exitAlignment" ):
                listener.exitAlignment(self)

        def accept(self, visitor:ParseTreeVisitor):
            if hasattr( visitor, "visitAlignment" ):
                return visitor.visitAlignment(self)
            else:
                return visitor.visitChildren(self)




    def alignment(self):

        localctx = VDParser.AlignmentContext(self, self._ctx, self.state)
        self.enterRule(localctx, 24, self.RULE_alignment)
        self._la = 0 # Token type
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 116
            _la = self._input.LA(1)
            if not((((_la) & ~0x3f) == 0 and ((1 << _la) & 258048) != 0)):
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


    class GapContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def NUMBER(self):
            return self.getToken(VDParser.NUMBER, 0)

        def getRuleIndex(self):
            return VDParser.RULE_gap

        def enterRule(self, listener:ParseTreeListener):
            if hasattr( listener, "enterGap" ):
                listener.enterGap(self)

        def exitRule(self, listener:ParseTreeListener):
            if hasattr( listener, "exitGap" ):
                listener.exitGap(self)

        def accept(self, visitor:ParseTreeVisitor):
            if hasattr( visitor, "visitGap" ):
                return visitor.visitGap(self)
            else:
                return visitor.visitChildren(self)




    def gap(self):

        localctx = VDParser.GapContext(self, self._ctx, self.state)
        self.enterRule(localctx, 26, self.RULE_gap)
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 118
            self.match(VDParser.T__17)
            self.state = 119
            self.match(VDParser.T__6)
            self.state = 120
            self.match(VDParser.NUMBER)
        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx





