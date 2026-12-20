# Generated from VD.g4 by ANTLR 4.13.2
from antlr4 import *
if "." in __name__:
    from .VDParser import VDParser
else:
    from VDParser import VDParser

# This class defines a complete listener for a parse tree produced by VDParser.
class VDListener(ParseTreeListener):

    # Enter a parse tree produced by VDParser#diagram.
    def enterDiagram(self, ctx:VDParser.DiagramContext):
        pass

    # Exit a parse tree produced by VDParser#diagram.
    def exitDiagram(self, ctx:VDParser.DiagramContext):
        pass


    # Enter a parse tree produced by VDParser#statement.
    def enterStatement(self, ctx:VDParser.StatementContext):
        pass

    # Exit a parse tree produced by VDParser#statement.
    def exitStatement(self, ctx:VDParser.StatementContext):
        pass


    # Enter a parse tree produced by VDParser#personDecl.
    def enterPersonDecl(self, ctx:VDParser.PersonDeclContext):
        pass

    # Exit a parse tree produced by VDParser#personDecl.
    def exitPersonDecl(self, ctx:VDParser.PersonDeclContext):
        pass


    # Enter a parse tree produced by VDParser#containerDecl.
    def enterContainerDecl(self, ctx:VDParser.ContainerDeclContext):
        pass

    # Exit a parse tree produced by VDParser#containerDecl.
    def exitContainerDecl(self, ctx:VDParser.ContainerDeclContext):
        pass


    # Enter a parse tree produced by VDParser#attribute.
    def enterAttribute(self, ctx:VDParser.AttributeContext):
        pass

    # Exit a parse tree produced by VDParser#attribute.
    def exitAttribute(self, ctx:VDParser.AttributeContext):
        pass


    # Enter a parse tree produced by VDParser#value.
    def enterValue(self, ctx:VDParser.ValueContext):
        pass

    # Exit a parse tree produced by VDParser#value.
    def exitValue(self, ctx:VDParser.ValueContext):
        pass



del VDParser