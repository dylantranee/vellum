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
        4,1,20,88,2,0,7,0,2,1,7,1,2,2,7,2,2,3,7,3,2,4,7,4,2,5,7,5,2,6,7,
        6,2,7,7,7,2,8,7,8,2,9,7,9,2,10,7,10,2,11,7,11,1,0,5,0,26,8,0,10,
        0,12,0,29,9,0,1,0,1,0,1,1,1,1,3,1,35,8,1,1,2,1,2,1,2,1,2,5,2,41,
        8,2,10,2,12,2,44,9,2,1,3,1,3,1,3,1,3,5,3,50,8,3,10,3,12,3,53,9,3,
        1,4,1,4,3,4,57,8,4,1,5,1,5,1,5,1,5,1,6,1,6,1,7,3,7,66,8,7,1,7,1,
        7,1,8,1,8,1,8,3,8,73,8,8,1,8,1,8,1,8,3,8,78,8,8,1,9,1,9,1,10,1,10,
        1,11,1,11,1,11,1,11,1,11,0,0,12,0,2,4,6,8,10,12,14,16,18,20,22,0,
        3,1,0,16,18,1,0,4,7,1,0,8,13,83,0,27,1,0,0,0,2,34,1,0,0,0,4,36,1,
        0,0,0,6,45,1,0,0,0,8,56,1,0,0,0,10,58,1,0,0,0,12,62,1,0,0,0,14,65,
        1,0,0,0,16,77,1,0,0,0,18,79,1,0,0,0,20,81,1,0,0,0,22,83,1,0,0,0,
        24,26,3,2,1,0,25,24,1,0,0,0,26,29,1,0,0,0,27,25,1,0,0,0,27,28,1,
        0,0,0,28,30,1,0,0,0,29,27,1,0,0,0,30,31,5,0,0,1,31,1,1,0,0,0,32,
        35,3,4,2,0,33,35,3,6,3,0,34,32,1,0,0,0,34,33,1,0,0,0,35,3,1,0,0,
        0,36,37,5,1,0,0,37,38,5,17,0,0,38,42,5,18,0,0,39,41,3,8,4,0,40,39,
        1,0,0,0,41,44,1,0,0,0,42,40,1,0,0,0,42,43,1,0,0,0,43,5,1,0,0,0,44,
        42,1,0,0,0,45,46,5,2,0,0,46,47,5,17,0,0,47,51,5,18,0,0,48,50,3,8,
        4,0,49,48,1,0,0,0,50,53,1,0,0,0,51,49,1,0,0,0,51,52,1,0,0,0,52,7,
        1,0,0,0,53,51,1,0,0,0,54,57,3,10,5,0,55,57,3,14,7,0,56,54,1,0,0,
        0,56,55,1,0,0,0,57,9,1,0,0,0,58,59,5,17,0,0,59,60,5,3,0,0,60,61,
        3,12,6,0,61,11,1,0,0,0,62,63,7,0,0,0,63,13,1,0,0,0,64,66,5,15,0,
        0,65,64,1,0,0,0,65,66,1,0,0,0,66,67,1,0,0,0,67,68,3,16,8,0,68,15,
        1,0,0,0,69,70,3,18,9,0,70,72,5,17,0,0,71,73,3,22,11,0,72,71,1,0,
        0,0,72,73,1,0,0,0,73,78,1,0,0,0,74,75,3,20,10,0,75,76,5,17,0,0,76,
        78,1,0,0,0,77,69,1,0,0,0,77,74,1,0,0,0,78,17,1,0,0,0,79,80,7,1,0,
        0,80,19,1,0,0,0,81,82,7,2,0,0,82,21,1,0,0,0,83,84,5,14,0,0,84,85,
        5,3,0,0,85,86,5,16,0,0,86,23,1,0,0,0,8,27,34,42,51,56,65,72,77
    ]

class VDParser ( Parser ):

    grammarFileName = "VD.g4"

    atn = ATNDeserializer().deserialize(serializedATN())

    decisionsToDFA = [ DFA(ds, i) for i, ds in enumerate(atn.decisionToState) ]

    sharedContextCache = PredictionContextCache()

    literalNames = [ "<INVALID>", "'person'", "'container'", "'='", "'right-of'", 
                     "'left-of'", "'above'", "'below'", "'align-left'", 
                     "'align-right'", "'align-center'", "'align-top'", "'align-bottom'", 
                     "'align-middle'", "'gap'" ]

    symbolicNames = [ "<INVALID>", "<INVALID>", "<INVALID>", "<INVALID>", 
                      "<INVALID>", "<INVALID>", "<INVALID>", "<INVALID>", 
                      "<INVALID>", "<INVALID>", "<INVALID>", "<INVALID>", 
                      "<INVALID>", "<INVALID>", "<INVALID>", "AXIS", "NUMBER", 
                      "ID", "STRING", "LINE_COMMENT", "WS" ]

    RULE_diagram = 0
    RULE_statement = 1
    RULE_personDecl = 2
    RULE_containerDecl = 3
    RULE_property = 4
    RULE_attribute = 5
    RULE_value = 6
    RULE_placement = 7
    RULE_relation = 8
    RULE_direction = 9
    RULE_alignment = 10
    RULE_gap = 11

    ruleNames =  [ "diagram", "statement", "personDecl", "containerDecl", 
                   "property", "attribute", "value", "placement", "relation", 
                   "direction", "alignment", "gap" ]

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
    AXIS=15
    NUMBER=16
    ID=17
    STRING=18
    LINE_COMMENT=19
    WS=20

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
            self.state = 27
            self._errHandler.sync(self)
            _la = self._input.LA(1)
            while _la==1 or _la==2:
                self.state = 24
                self.statement()
                self.state = 29
                self._errHandler.sync(self)
                _la = self._input.LA(1)

            self.state = 30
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
            self.state = 34
            self._errHandler.sync(self)
            token = self._input.LA(1)
            if token in [1]:
                self.enterOuterAlt(localctx, 1)
                self.state = 32
                self.personDecl()
                pass
            elif token in [2]:
                self.enterOuterAlt(localctx, 2)
                self.state = 33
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
        self._la = 0 # Token type
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 36
            self.match(VDParser.T__0)
            self.state = 37
            self.match(VDParser.ID)
            self.state = 38
            self.match(VDParser.STRING)
            self.state = 42
            self._errHandler.sync(self)
            _la = self._input.LA(1)
            while (((_la) & ~0x3f) == 0 and ((1 << _la) & 180208) != 0):
                self.state = 39
                self.property_()
                self.state = 44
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
        self._la = 0 # Token type
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 45
            self.match(VDParser.T__1)
            self.state = 46
            self.match(VDParser.ID)
            self.state = 47
            self.match(VDParser.STRING)
            self.state = 51
            self._errHandler.sync(self)
            _la = self._input.LA(1)
            while (((_la) & ~0x3f) == 0 and ((1 << _la) & 180208) != 0):
                self.state = 48
                self.property_()
                self.state = 53
                self._errHandler.sync(self)
                _la = self._input.LA(1)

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
        self.enterRule(localctx, 8, self.RULE_property)
        try:
            self.state = 56
            self._errHandler.sync(self)
            token = self._input.LA(1)
            if token in [17]:
                self.enterOuterAlt(localctx, 1)
                self.state = 54
                self.attribute()
                pass
            elif token in [4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 15]:
                self.enterOuterAlt(localctx, 2)
                self.state = 55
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
        self.enterRule(localctx, 10, self.RULE_attribute)
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 58
            self.match(VDParser.ID)
            self.state = 59
            self.match(VDParser.T__2)
            self.state = 60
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
        self.enterRule(localctx, 12, self.RULE_value)
        self._la = 0 # Token type
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 62
            _la = self._input.LA(1)
            if not((((_la) & ~0x3f) == 0 and ((1 << _la) & 458752) != 0)):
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
        self.enterRule(localctx, 14, self.RULE_placement)
        self._la = 0 # Token type
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 65
            self._errHandler.sync(self)
            _la = self._input.LA(1)
            if _la==15:
                self.state = 64
                self.match(VDParser.AXIS)


            self.state = 67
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
        self.enterRule(localctx, 16, self.RULE_relation)
        self._la = 0 # Token type
        try:
            self.state = 77
            self._errHandler.sync(self)
            token = self._input.LA(1)
            if token in [4, 5, 6, 7]:
                self.enterOuterAlt(localctx, 1)
                self.state = 69
                self.direction()
                self.state = 70
                self.match(VDParser.ID)
                self.state = 72
                self._errHandler.sync(self)
                _la = self._input.LA(1)
                if _la==14:
                    self.state = 71
                    self.gap()


                pass
            elif token in [8, 9, 10, 11, 12, 13]:
                self.enterOuterAlt(localctx, 2)
                self.state = 74
                self.alignment()
                self.state = 75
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
        self.enterRule(localctx, 18, self.RULE_direction)
        self._la = 0 # Token type
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 79
            _la = self._input.LA(1)
            if not((((_la) & ~0x3f) == 0 and ((1 << _la) & 240) != 0)):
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
        self.enterRule(localctx, 20, self.RULE_alignment)
        self._la = 0 # Token type
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 81
            _la = self._input.LA(1)
            if not((((_la) & ~0x3f) == 0 and ((1 << _la) & 16128) != 0)):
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
        self.enterRule(localctx, 22, self.RULE_gap)
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 83
            self.match(VDParser.T__13)
            self.state = 84
            self.match(VDParser.T__2)
            self.state = 85
            self.match(VDParser.NUMBER)
        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx





