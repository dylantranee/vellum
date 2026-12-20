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


    # Enter a parse tree produced by VDParser#themeDecl.
    def enterThemeDecl(self, ctx:VDParser.ThemeDeclContext):
        pass

    # Exit a parse tree produced by VDParser#themeDecl.
    def exitThemeDecl(self, ctx:VDParser.ThemeDeclContext):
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


    # Enter a parse tree produced by VDParser#systemDecl.
    def enterSystemDecl(self, ctx:VDParser.SystemDeclContext):
        pass

    # Exit a parse tree produced by VDParser#systemDecl.
    def exitSystemDecl(self, ctx:VDParser.SystemDeclContext):
        pass


    # Enter a parse tree produced by VDParser#relationshipDecl.
    def enterRelationshipDecl(self, ctx:VDParser.RelationshipDeclContext):
        pass

    # Exit a parse tree produced by VDParser#relationshipDecl.
    def exitRelationshipDecl(self, ctx:VDParser.RelationshipDeclContext):
        pass


    # Enter a parse tree produced by VDParser#property.
    def enterProperty(self, ctx:VDParser.PropertyContext):
        pass

    # Exit a parse tree produced by VDParser#property.
    def exitProperty(self, ctx:VDParser.PropertyContext):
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


    # Enter a parse tree produced by VDParser#placement.
    def enterPlacement(self, ctx:VDParser.PlacementContext):
        pass

    # Exit a parse tree produced by VDParser#placement.
    def exitPlacement(self, ctx:VDParser.PlacementContext):
        pass


    # Enter a parse tree produced by VDParser#relation.
    def enterRelation(self, ctx:VDParser.RelationContext):
        pass

    # Exit a parse tree produced by VDParser#relation.
    def exitRelation(self, ctx:VDParser.RelationContext):
        pass


    # Enter a parse tree produced by VDParser#direction.
    def enterDirection(self, ctx:VDParser.DirectionContext):
        pass

    # Exit a parse tree produced by VDParser#direction.
    def exitDirection(self, ctx:VDParser.DirectionContext):
        pass


    # Enter a parse tree produced by VDParser#alignment.
    def enterAlignment(self, ctx:VDParser.AlignmentContext):
        pass

    # Exit a parse tree produced by VDParser#alignment.
    def exitAlignment(self, ctx:VDParser.AlignmentContext):
        pass


    # Enter a parse tree produced by VDParser#gap.
    def enterGap(self, ctx:VDParser.GapContext):
        pass

    # Exit a parse tree produced by VDParser#gap.
    def exitGap(self, ctx:VDParser.GapContext):
        pass



del VDParser