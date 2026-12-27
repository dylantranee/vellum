grammar Vellum;

// The lexer never makes SOURCE: the parser adapter retypes an ID that starts a
// line and is followed by '->', so no statement before it can take it. An ID that starts a
// placement line in the braces of a group, a system or a container is retyped to PLACED.
tokens { SOURCE, PLACED }

// Newlines are insignificant. Comments start with // (# is for hex colors).

diagram       : statement* EOF ;

statement     : themeDecl
              | personDecl
              | containerDecl
              | systemDecl
              | groupDecl
              | relationshipDecl
              ;

themeDecl     : keyword='theme' themeKind[$keyword.line] attribute* ;

// A newline matters here: a kind on the next line starts a statement.
themeKind[int line] : {$start.line == $line}? kind=( 'person' | 'container' | 'system' | 'component' | ID ) ;

personDecl    : 'person' ID STRING property* ;

containerDecl : 'container' ID STRING property* ( '{' ( componentDecl | relationshipDecl | blockPlacement )* '}' )? ;

systemDecl    : 'system' ID STRING property* ( '{' ( containerDecl | relationshipDecl | blockPlacement )* '}' )? ;

groupDecl     : 'group' STRING '{' ( personDecl | systemDecl | relationshipDecl | blockPlacement )* '}' ;

componentDecl : 'component' ID STRING property* ;

relationshipDecl : source=( SOURCE | ID ) '->' target=ID STRING attribute* ;

// For the drawing of what the system or container holds; in a group, the landscape.
blockPlacement : PLACED placement+ ;

property      : attribute
              | placement
              ;

attribute     : ID '=' value ;

value         : STRING | ID | NUMBER | HEX ;

placement     : direction ID gap?
              | alignment ID
              ;

direction     : 'right-of' | 'left-of' | 'above' | 'below' ;

alignment     : 'align-left' | 'align-right' | 'align-center'
              | 'align-top' | 'align-bottom' | 'align-middle'
              ;

gap           : 'gap' '=' NUMBER ;

HEX          : '#' [0-9a-zA-Z]+ ;
NUMBER       : [0-9]+ ( '.' [0-9]+ )? ;
ID           : [a-zA-Z_] [a-zA-Z0-9_]* ;
STRING       : '"' ( ~["\\\r\n] | '\\' . )* '"' ;
LINE_COMMENT : '//' ~[\r\n]* -> channel(HIDDEN) ;
WS           : [ \t\r\n]+ -> skip ;
