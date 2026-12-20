grammar VD;

// Newlines are insignificant. Comments start with // (# is for hex colors).

diagram    : statement* EOF ;

statement  : personDecl ;

personDecl : 'person' ID STRING attribute* ;

attribute  : ID '=' STRING ;

ID           : [a-zA-Z_] [a-zA-Z0-9_]* ;
STRING       : '"' ( ~["\\\r\n] | '\\' . )* '"' ;
LINE_COMMENT : '//' ~[\r\n]* -> skip ;
WS           : [ \t\r\n]+ -> skip ;
