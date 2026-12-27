grammar Vellum;

tokens { SOURCE, PLACED }

diagram          : statement* EOF ;

statement        : groupDecl
                 | personDecl
                 | systemDecl
                 | containerDecl
                 | relationshipDecl
                 | themeDecl
                 ;

groupDecl        : 'group' STRING '{' ( personDecl | systemDecl | relationshipDecl | blockPlacement )* '}' ;

personDecl       : 'person' ID STRING property* ;

systemDecl       : 'system' ID STRING property* ( '{' ( containerDecl | relationshipDecl | blockPlacement )* '}' )? ;

containerDecl    : 'container' ID STRING property* ( '{' ( componentDecl | relationshipDecl | blockPlacement )* '}' )? ;

componentDecl    : 'component' ID STRING property* ;

relationshipDecl : source=( SOURCE | ID ) '->' target=ID STRING attribute* ;

themeDecl        : keyword='theme' themeKind[$keyword.line] attribute* ;

themeKind[int line] : {$start.line == $line}? kind=( 'person' | 'system' | 'container' | 'component' | ID ) ;

property         : attribute | placement ;

attribute        : ID '=' value ;

value            : ID | STRING | NUMBER | HEX ;

blockPlacement   : PLACED placement+ ;

placement        : direction ID gap?
                 | alignment ID
                 ;

direction        : 'left-of' | 'right-of' | 'above' | 'below' ;

alignment        : 'align-left' | 'align-center' | 'align-right'
                 | 'align-top' | 'align-middle' | 'align-bottom'
                 ;

gap              : 'gap' '=' NUMBER ;

ID           : [a-zA-Z_] [a-zA-Z0-9_]* ;
STRING       : '"' ( ~["\\\r\n] | '\\' . )* '"' ;
NUMBER       : [0-9]+ ( '.' [0-9]+ )? ;
HEX          : '#' [0-9a-zA-Z]+ ;
LINE_COMMENT : '//' ~[\r\n]* -> channel(HIDDEN) ;
WS           : [ \t\r\n]+ -> skip ;
