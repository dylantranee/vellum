grammar Vellum;

// The lexer never makes SOURCE: the parser adapter retypes an ID that starts a
// line and is followed by '->', so no statement before it can take it. Nor does
// it make SCOPE: the adapter retypes the id after a view's kind on the same line,
// so a view without one never takes it from the next line. An ID that starts a
// placement line in the braces of a system or a container is retyped to PLACED.
tokens { SOURCE, SCOPE, PLACED }

// Newlines are insignificant. Comments start with // (# is for hex colors).

diagram       : statement* EOF ;

statement     : themeDecl
              | personDecl
              | containerDecl
              | systemDecl
              | groupDecl
              | relationshipDecl
              | viewDecl
              ;

themeDecl     : keyword='theme' themeKind[$keyword.line] attribute* ;

// A newline matters here, in viewKind and in SCOPE: a kind on the next line starts
// a statement.
themeKind[int line] : {$start.line == $line}? kind=( 'person' | 'container' | 'system' | 'component' | ID ) ;

personDecl    : 'person' ID STRING property* ;

containerDecl : 'container' ID STRING property* ( '{' ( componentDecl | relationshipDecl | blockPlacement )* '}' )? ;

systemDecl    : 'system' ID STRING property* ( '{' ( containerDecl | relationshipDecl | blockPlacement )* '}' )? ;

groupDecl     : 'group' STRING '{' ( personDecl | systemDecl | relationshipDecl )* '}' ;

componentDecl : 'component' ID STRING property* ;

relationshipDecl : source=( SOURCE | ID ) '->' target=ID STRING attribute* ;

viewDecl      : keyword='view' viewKind[$keyword.line] SCOPE? ( '{' viewLine* '}' )? ;

// The kinds are not keywords. Three keywords are accepted so that a near miss,
// 'view container x', is reported as an unknown kind.
viewKind[int line] : {$start.line == $line}? kind=( ID | 'container' | 'component' | 'system' ) ;

viewLine      : viewPlacement
              | viewHide
              | viewSides
              ;

viewPlacement : ID placement+ ;

// For the drawing of what the system or container holds.
blockPlacement : PLACED placement+ ;

viewHide      : 'hide' ID ;

// A description is accepted so that the parser adapter can report it.
viewSides     : source=( SOURCE | ID ) '->' target=ID STRING? attribute* ;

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
