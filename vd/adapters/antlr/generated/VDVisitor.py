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


    # Visit a parse tree produced by VDParser#themeDecl.
    def visitThemeDecl(self, ctx:VDParser.ThemeDeclContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by VDParser#personDecl.
    def visitPersonDecl(self, ctx:VDParser.PersonDeclContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by VDParser#containerDecl.
    def visitContainerDecl(self, ctx:VDParser.ContainerDeclContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by VDParser#systemDecl.
    def visitSystemDecl(self, ctx:VDParser.SystemDeclContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by VDParser#relationshipDecl.
    def visitRelationshipDecl(self, ctx:VDParser.RelationshipDeclContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by VDParser#property.
    def visitProperty(self, ctx:VDParser.PropertyContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by VDParser#attribute.
    def visitAttribute(self, ctx:VDParser.AttributeContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by VDParser#value.
    def visitValue(self, ctx:VDParser.ValueContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by VDParser#placement.
    def visitPlacement(self, ctx:VDParser.PlacementContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by VDParser#relation.
    def visitRelation(self, ctx:VDParser.RelationContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by VDParser#direction.
    def visitDirection(self, ctx:VDParser.DirectionContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by VDParser#alignment.
    def visitAlignment(self, ctx:VDParser.AlignmentContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by VDParser#gap.
    def visitGap(self, ctx:VDParser.GapContext):
        return self.visitChildren(ctx)



del VDParser