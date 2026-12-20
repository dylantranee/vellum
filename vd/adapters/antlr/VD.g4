grammar VD;

// Newlines are insignificant. Comments start with // (# is for hex colors).

diagram       : statement* EOF ;

statement     : personDecl
              | containerDecl
              ;

personDecl    : 'person' ID STRING attribute* ;

containerDecl : 'container' ID STRING attribute* ;

attribute     : ID '=' value ;

value         : STRING | ID ;

ID           : [a-zA-Z_] [a-zA-Z0-9_]* ;
STRING       : '"' ( ~["\\\r\n] | '\\' . )* '"' ;
LINE_COMMENT : '//' ~[\r\n]* -> skip ;
WS           : [ \t\r\n]+ -> skip ;
