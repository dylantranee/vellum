grammar Vellum;

// The lexer never makes SOURCE: the parser adapter retypes an ID that starts a
// line and is followed by '->', so no statement before it can take it.
tokens { SOURCE }

// Newlines are insignificant. Comments start with // (# is for hex colors).

diagram       : statement* EOF ;

statement     : themeDecl
              | personDecl
              | containerDecl
              | systemDecl
              | relationshipDecl
              ;

themeDecl     : keyword='theme' themeKind[$keyword.line] attribute* ;

// The one place a newline matters: a kind on the next line starts a statement.
themeKind[int line] : {$start.line == $line}? kind=( 'person' | 'container' | 'system' | ID ) ;

personDecl    : 'person' ID STRING property* ;

containerDecl : 'container' ID STRING property* ;

systemDecl    : 'system' ID STRING attribute* ( '{' containerDecl* '}' )? ;

relationshipDecl : source=( SOURCE | ID ) '->' target=ID STRING attribute* ;

property      : attribute
              | placement
              ;

attribute     : ID '=' value ;

value         : STRING | ID | NUMBER | HEX ;

// x: 120 pins a coordinate; anything else is relative to another element.
placement     : AXIS NUMBER
              | AXIS? relation
              ;

relation      : direction ID gap?
              | alignment ID
              ;

direction     : 'right-of' | 'left-of' | 'above' | 'below' ;

alignment     : 'align-left' | 'align-right' | 'align-center'
              | 'align-top' | 'align-bottom' | 'align-middle'
              ;

gap           : 'gap' '=' NUMBER ;

AXIS         : [xy] ':' ;
HEX          : '#' [0-9a-zA-Z]+ ;
NUMBER       : [0-9]+ ( '.' [0-9]+ )? ;
ID           : [a-zA-Z_] [a-zA-Z0-9_]* ;
STRING       : '"' ( ~["\\\r\n] | '\\' . )* '"' ;
LINE_COMMENT : '//' ~[\r\n]* -> channel(HIDDEN) ;
WS           : [ \t\r\n]+ -> skip ;
