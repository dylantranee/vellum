# Generated from Vellum.g4 by ANTLR 4.13.2
from antlr4 import *
if "." in __name__:
    from .VellumParser import VellumParser
else:
    from VellumParser import VellumParser

# This class defines a complete generic visitor for a parse tree produced by VellumParser.

class VellumVisitor(ParseTreeVisitor):

    # Visit a parse tree produced by VellumParser#diagram.
    def visitDiagram(self, ctx:VellumParser.DiagramContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by VellumParser#statement.
    def visitStatement(self, ctx:VellumParser.StatementContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by VellumParser#themeDecl.
    def visitThemeDecl(self, ctx:VellumParser.ThemeDeclContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by VellumParser#themeKind.
    def visitThemeKind(self, ctx:VellumParser.ThemeKindContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by VellumParser#personDecl.
    def visitPersonDecl(self, ctx:VellumParser.PersonDeclContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by VellumParser#containerDecl.
    def visitContainerDecl(self, ctx:VellumParser.ContainerDeclContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by VellumParser#systemDecl.
    def visitSystemDecl(self, ctx:VellumParser.SystemDeclContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by VellumParser#groupDecl.
    def visitGroupDecl(self, ctx:VellumParser.GroupDeclContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by VellumParser#componentDecl.
    def visitComponentDecl(self, ctx:VellumParser.ComponentDeclContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by VellumParser#relationshipDecl.
    def visitRelationshipDecl(self, ctx:VellumParser.RelationshipDeclContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by VellumParser#viewDecl.
    def visitViewDecl(self, ctx:VellumParser.ViewDeclContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by VellumParser#viewKind.
    def visitViewKind(self, ctx:VellumParser.ViewKindContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by VellumParser#viewLine.
    def visitViewLine(self, ctx:VellumParser.ViewLineContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by VellumParser#viewPlacement.
    def visitViewPlacement(self, ctx:VellumParser.ViewPlacementContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by VellumParser#blockPlacement.
    def visitBlockPlacement(self, ctx:VellumParser.BlockPlacementContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by VellumParser#viewHide.
    def visitViewHide(self, ctx:VellumParser.ViewHideContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by VellumParser#viewSides.
    def visitViewSides(self, ctx:VellumParser.ViewSidesContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by VellumParser#property.
    def visitProperty(self, ctx:VellumParser.PropertyContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by VellumParser#attribute.
    def visitAttribute(self, ctx:VellumParser.AttributeContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by VellumParser#value.
    def visitValue(self, ctx:VellumParser.ValueContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by VellumParser#placement.
    def visitPlacement(self, ctx:VellumParser.PlacementContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by VellumParser#relation.
    def visitRelation(self, ctx:VellumParser.RelationContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by VellumParser#direction.
    def visitDirection(self, ctx:VellumParser.DirectionContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by VellumParser#alignment.
    def visitAlignment(self, ctx:VellumParser.AlignmentContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by VellumParser#gap.
    def visitGap(self, ctx:VellumParser.GapContext):
        return self.visitChildren(ctx)



del VellumParser