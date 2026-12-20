# Generated from VD.g4 by ANTLR 4.13.2
from antlr4 import *
if "." in __name__:
    from .VDParser import VDParser
else:
    from VDParser import VDParser

# This class defines a complete generic visitor for a parse tree produced by VDParser.

class VDVisitor(ParseTreeVisitor):

    # Visit a parse tree produced by VDParser#diagram.
    def visitDiagram(self, ctx:VDParser.DiagramContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by VDParser#statement.
    def visitStatement(self, ctx:VDParser.StatementContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by VDParser#personDecl.
    def visitPersonDecl(self, ctx:VDParser.PersonDeclContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by VDParser#containerDecl.
    def visitContainerDecl(self, ctx:VDParser.ContainerDeclContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by VDParser#attribute.
    def visitAttribute(self, ctx:VDParser.AttributeContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by VDParser#value.
    def visitValue(self, ctx:VDParser.ValueContext):
        return self.visitChildren(ctx)



del VDParser