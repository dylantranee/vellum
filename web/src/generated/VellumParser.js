// Generated from Vellum.g4 by ANTLR 4.13.2
// jshint ignore: start
import antlr4 from 'antlr4';
import VellumListener from './VellumListener.js';
const serializedATN = [4,1,29,182,2,0,7,0,2,1,7,1,2,2,7,2,2,3,7,3,2,4,7,
4,2,5,7,5,2,6,7,6,2,7,7,7,2,8,7,8,2,9,7,9,2,10,7,10,2,11,7,11,2,12,7,12,
2,13,7,13,2,14,7,14,2,15,7,15,2,16,7,16,2,17,7,17,1,0,5,0,38,8,0,10,0,12,
0,41,9,0,1,0,1,0,1,1,1,1,1,1,1,1,1,1,1,1,3,1,51,8,1,1,2,1,2,1,2,5,2,56,8,
2,10,2,12,2,59,9,2,1,3,1,3,1,3,1,4,1,4,1,4,1,4,5,4,68,8,4,10,4,12,4,71,9,
4,1,5,1,5,1,5,1,5,5,5,77,8,5,10,5,12,5,80,9,5,1,5,1,5,1,5,1,5,5,5,86,8,5,
10,5,12,5,89,9,5,1,5,3,5,92,8,5,1,6,1,6,1,6,1,6,5,6,98,8,6,10,6,12,6,101,
9,6,1,6,1,6,1,6,1,6,5,6,107,8,6,10,6,12,6,110,9,6,1,6,3,6,113,8,6,1,7,1,
7,1,7,1,7,1,7,1,7,1,7,5,7,122,8,7,10,7,12,7,125,9,7,1,7,1,7,1,8,1,8,1,8,
1,8,5,8,133,8,8,10,8,12,8,136,9,8,1,9,1,9,1,9,1,9,1,9,5,9,143,8,9,10,9,12,
9,146,9,9,1,10,1,10,4,10,150,8,10,11,10,12,10,151,1,11,1,11,3,11,156,8,11,
1,12,1,12,1,12,1,12,1,13,1,13,1,14,1,14,1,14,3,14,167,8,14,1,14,1,14,1,14,
3,14,172,8,14,1,15,1,15,1,16,1,16,1,17,1,17,1,17,1,17,1,17,0,0,18,0,2,4,
6,8,10,12,14,16,18,20,22,24,26,28,30,32,34,0,5,2,0,2,5,24,24,2,0,24,24,28,
28,1,0,22,25,1,0,11,14,1,0,15,20,191,0,39,1,0,0,0,2,50,1,0,0,0,4,52,1,0,
0,0,6,60,1,0,0,0,8,63,1,0,0,0,10,72,1,0,0,0,12,93,1,0,0,0,14,114,1,0,0,0,
16,128,1,0,0,0,18,137,1,0,0,0,20,147,1,0,0,0,22,155,1,0,0,0,24,157,1,0,0,
0,26,161,1,0,0,0,28,171,1,0,0,0,30,173,1,0,0,0,32,175,1,0,0,0,34,177,1,0,
0,0,36,38,3,2,1,0,37,36,1,0,0,0,38,41,1,0,0,0,39,37,1,0,0,0,39,40,1,0,0,
0,40,42,1,0,0,0,41,39,1,0,0,0,42,43,5,0,0,1,43,1,1,0,0,0,44,51,3,4,2,0,45,
51,3,8,4,0,46,51,3,10,5,0,47,51,3,12,6,0,48,51,3,14,7,0,49,51,3,18,9,0,50,
44,1,0,0,0,50,45,1,0,0,0,50,46,1,0,0,0,50,47,1,0,0,0,50,48,1,0,0,0,50,49,
1,0,0,0,51,3,1,0,0,0,52,53,5,1,0,0,53,57,3,6,3,0,54,56,3,24,12,0,55,54,1,
0,0,0,56,59,1,0,0,0,57,55,1,0,0,0,57,58,1,0,0,0,58,5,1,0,0,0,59,57,1,0,0,
0,60,61,4,3,0,1,61,62,7,0,0,0,62,7,1,0,0,0,63,64,5,2,0,0,64,65,5,24,0,0,
65,69,5,25,0,0,66,68,3,22,11,0,67,66,1,0,0,0,68,71,1,0,0,0,69,67,1,0,0,0,
69,70,1,0,0,0,70,9,1,0,0,0,71,69,1,0,0,0,72,73,5,3,0,0,73,74,5,24,0,0,74,
78,5,25,0,0,75,77,3,22,11,0,76,75,1,0,0,0,77,80,1,0,0,0,78,76,1,0,0,0,78,
79,1,0,0,0,79,91,1,0,0,0,80,78,1,0,0,0,81,87,5,6,0,0,82,86,3,16,8,0,83,86,
3,18,9,0,84,86,3,20,10,0,85,82,1,0,0,0,85,83,1,0,0,0,85,84,1,0,0,0,86,89,
1,0,0,0,87,85,1,0,0,0,87,88,1,0,0,0,88,90,1,0,0,0,89,87,1,0,0,0,90,92,5,
7,0,0,91,81,1,0,0,0,91,92,1,0,0,0,92,11,1,0,0,0,93,94,5,4,0,0,94,95,5,24,
0,0,95,99,5,25,0,0,96,98,3,22,11,0,97,96,1,0,0,0,98,101,1,0,0,0,99,97,1,
0,0,0,99,100,1,0,0,0,100,112,1,0,0,0,101,99,1,0,0,0,102,108,5,6,0,0,103,
107,3,10,5,0,104,107,3,18,9,0,105,107,3,20,10,0,106,103,1,0,0,0,106,104,
1,0,0,0,106,105,1,0,0,0,107,110,1,0,0,0,108,106,1,0,0,0,108,109,1,0,0,0,
109,111,1,0,0,0,110,108,1,0,0,0,111,113,5,7,0,0,112,102,1,0,0,0,112,113,
1,0,0,0,113,13,1,0,0,0,114,115,5,8,0,0,115,116,5,25,0,0,116,123,5,6,0,0,
117,122,3,8,4,0,118,122,3,12,6,0,119,122,3,18,9,0,120,122,3,20,10,0,121,
117,1,0,0,0,121,118,1,0,0,0,121,119,1,0,0,0,121,120,1,0,0,0,122,125,1,0,
0,0,123,121,1,0,0,0,123,124,1,0,0,0,124,126,1,0,0,0,125,123,1,0,0,0,126,
127,5,7,0,0,127,15,1,0,0,0,128,129,5,5,0,0,129,130,5,24,0,0,130,134,5,25,
0,0,131,133,3,22,11,0,132,131,1,0,0,0,133,136,1,0,0,0,134,132,1,0,0,0,134,
135,1,0,0,0,135,17,1,0,0,0,136,134,1,0,0,0,137,138,7,1,0,0,138,139,5,9,0,
0,139,140,5,24,0,0,140,144,5,25,0,0,141,143,3,24,12,0,142,141,1,0,0,0,143,
146,1,0,0,0,144,142,1,0,0,0,144,145,1,0,0,0,145,19,1,0,0,0,146,144,1,0,0,
0,147,149,5,29,0,0,148,150,3,28,14,0,149,148,1,0,0,0,150,151,1,0,0,0,151,
149,1,0,0,0,151,152,1,0,0,0,152,21,1,0,0,0,153,156,3,24,12,0,154,156,3,28,
14,0,155,153,1,0,0,0,155,154,1,0,0,0,156,23,1,0,0,0,157,158,5,24,0,0,158,
159,5,10,0,0,159,160,3,26,13,0,160,25,1,0,0,0,161,162,7,2,0,0,162,27,1,0,
0,0,163,164,3,30,15,0,164,166,5,24,0,0,165,167,3,34,17,0,166,165,1,0,0,0,
166,167,1,0,0,0,167,172,1,0,0,0,168,169,3,32,16,0,169,170,5,24,0,0,170,172,
1,0,0,0,171,163,1,0,0,0,171,168,1,0,0,0,172,29,1,0,0,0,173,174,7,3,0,0,174,
31,1,0,0,0,175,176,7,4,0,0,176,33,1,0,0,0,177,178,5,21,0,0,178,179,5,10,
0,0,179,180,5,23,0,0,180,35,1,0,0,0,20,39,50,57,69,78,85,87,91,99,106,108,
112,121,123,134,144,151,155,166,171];


const atn = new antlr4.atn.ATNDeserializer().deserialize(serializedATN);

const decisionsToDFA = atn.decisionToState.map( (ds, index) => new antlr4.dfa.DFA(ds, index) );

const sharedContextCache = new antlr4.atn.PredictionContextCache();

export default class VellumParser extends antlr4.Parser {

    static grammarFileName = "Vellum.g4";
    static literalNames = [ null, "'theme'", "'person'", "'container'", 
                            "'system'", "'component'", "'{'", "'}'", "'group'", 
                            "'->'", "'='", "'right-of'", "'left-of'", "'above'", 
                            "'below'", "'align-left'", "'align-right'", 
                            "'align-center'", "'align-top'", "'align-bottom'", 
                            "'align-middle'", "'gap'" ];
    static symbolicNames = [ null, null, null, null, null, null, null, null, 
                             null, null, null, null, null, null, null, null, 
                             null, null, null, null, null, null, "HEX", 
                             "NUMBER", "ID", "STRING", "LINE_COMMENT", "WS", 
                             "SOURCE", "PLACED" ];
    static ruleNames = [ "diagram", "statement", "themeDecl", "themeKind", 
                         "personDecl", "containerDecl", "systemDecl", "groupDecl", 
                         "componentDecl", "relationshipDecl", "blockPlacement", 
                         "property", "attribute", "value", "placement", 
                         "direction", "alignment", "gap" ];

    constructor(input) {
        super(input);
        this._interp = new antlr4.atn.ParserATNSimulator(this, atn, decisionsToDFA, sharedContextCache);
        this.ruleNames = VellumParser.ruleNames;
        this.literalNames = VellumParser.literalNames;
        this.symbolicNames = VellumParser.symbolicNames;
    }

    sempred(localctx, ruleIndex, predIndex) {
    	switch(ruleIndex) {
    	case 3:
    	    		return this.themeKind_sempred(localctx, predIndex);
        default:
            throw "No predicate with index:" + ruleIndex;
       }
    }

    themeKind_sempred(localctx, predIndex) {
    	switch(predIndex) {
    		case 0:
    			return localctx.start.line == localctx.line;
    		default:
    			throw "No predicate with index:" + predIndex;
    	}
    };




	diagram() {
	    let localctx = new DiagramContext(this, this._ctx, this.state);
	    this.enterRule(localctx, 0, VellumParser.RULE_diagram);
	    var _la = 0;
	    try {
	        this.enterOuterAlt(localctx, 1);
	        this.state = 39;
	        this._errHandler.sync(this);
	        _la = this._input.LA(1);
	        while((((_la) & ~0x1f) === 0 && ((1 << _la) & 285212958) !== 0)) {
	            this.state = 36;
	            this.statement();
	            this.state = 41;
	            this._errHandler.sync(this);
	            _la = this._input.LA(1);
	        }
	        this.state = 42;
	        this.match(VellumParser.EOF);
	    } catch (re) {
	    	if(re instanceof antlr4.error.RecognitionException) {
		        localctx.exception = re;
		        this._errHandler.reportError(this, re);
		        this._errHandler.recover(this, re);
		    } else {
		    	throw re;
		    }
	    } finally {
	        this.exitRule();
	    }
	    return localctx;
	}



	statement() {
	    let localctx = new StatementContext(this, this._ctx, this.state);
	    this.enterRule(localctx, 2, VellumParser.RULE_statement);
	    try {
	        this.state = 50;
	        this._errHandler.sync(this);
	        switch(this._input.LA(1)) {
	        case 1:
	            this.enterOuterAlt(localctx, 1);
	            this.state = 44;
	            this.themeDecl();
	            break;
	        case 2:
	            this.enterOuterAlt(localctx, 2);
	            this.state = 45;
	            this.personDecl();
	            break;
	        case 3:
	            this.enterOuterAlt(localctx, 3);
	            this.state = 46;
	            this.containerDecl();
	            break;
	        case 4:
	            this.enterOuterAlt(localctx, 4);
	            this.state = 47;
	            this.systemDecl();
	            break;
	        case 8:
	            this.enterOuterAlt(localctx, 5);
	            this.state = 48;
	            this.groupDecl();
	            break;
	        case 24:
	        case 28:
	            this.enterOuterAlt(localctx, 6);
	            this.state = 49;
	            this.relationshipDecl();
	            break;
	        default:
	            throw new antlr4.error.NoViableAltException(this);
	        }
	    } catch (re) {
	    	if(re instanceof antlr4.error.RecognitionException) {
		        localctx.exception = re;
		        this._errHandler.reportError(this, re);
		        this._errHandler.recover(this, re);
		    } else {
		    	throw re;
		    }
	    } finally {
	        this.exitRule();
	    }
	    return localctx;
	}



	themeDecl() {
	    let localctx = new ThemeDeclContext(this, this._ctx, this.state);
	    this.enterRule(localctx, 4, VellumParser.RULE_themeDecl);
	    try {
	        this.enterOuterAlt(localctx, 1);
	        this.state = 52;
	        localctx.keyword = this.match(VellumParser.T__0);
	        this.state = 53;
	        this.themeKind((localctx.keyword == null ? 0 : localctx.keyword.line));
	        this.state = 57;
	        this._errHandler.sync(this);
	        var _alt = this._interp.adaptivePredict(this._input,2,this._ctx)
	        while(_alt!=2 && _alt!=antlr4.atn.ATN.INVALID_ALT_NUMBER) {
	            if(_alt===1) {
	                this.state = 54;
	                this.attribute(); 
	            }
	            this.state = 59;
	            this._errHandler.sync(this);
	            _alt = this._interp.adaptivePredict(this._input,2,this._ctx);
	        }

	    } catch (re) {
	    	if(re instanceof antlr4.error.RecognitionException) {
		        localctx.exception = re;
		        this._errHandler.reportError(this, re);
		        this._errHandler.recover(this, re);
		    } else {
		    	throw re;
		    }
	    } finally {
	        this.exitRule();
	    }
	    return localctx;
	}



	themeKind(line) {
	    let localctx = new ThemeKindContext(this, this._ctx, this.state, line);
	    this.enterRule(localctx, 6, VellumParser.RULE_themeKind);
	    var _la = 0;
	    try {
	        this.enterOuterAlt(localctx, 1);
	        this.state = 60;
	        if (!( localctx.start.line == localctx.line)) {
	            throw new antlr4.error.FailedPredicateException(this, "$start.line == $line");
	        }
	        this.state = 61;
	        localctx.kind = this._input.LT(1);
	        _la = this._input.LA(1);
	        if(!((((_la) & ~0x1f) === 0 && ((1 << _la) & 16777276) !== 0))) {
	            localctx.kind = this._errHandler.recoverInline(this);
	        }
	        else {
	        	this._errHandler.reportMatch(this);
	            this.consume();
	        }
	    } catch (re) {
	    	if(re instanceof antlr4.error.RecognitionException) {
		        localctx.exception = re;
		        this._errHandler.reportError(this, re);
		        this._errHandler.recover(this, re);
		    } else {
		    	throw re;
		    }
	    } finally {
	        this.exitRule();
	    }
	    return localctx;
	}



	personDecl() {
	    let localctx = new PersonDeclContext(this, this._ctx, this.state);
	    this.enterRule(localctx, 8, VellumParser.RULE_personDecl);
	    try {
	        this.enterOuterAlt(localctx, 1);
	        this.state = 63;
	        this.match(VellumParser.T__1);
	        this.state = 64;
	        this.match(VellumParser.ID);
	        this.state = 65;
	        this.match(VellumParser.STRING);
	        this.state = 69;
	        this._errHandler.sync(this);
	        var _alt = this._interp.adaptivePredict(this._input,3,this._ctx)
	        while(_alt!=2 && _alt!=antlr4.atn.ATN.INVALID_ALT_NUMBER) {
	            if(_alt===1) {
	                this.state = 66;
	                this.property(); 
	            }
	            this.state = 71;
	            this._errHandler.sync(this);
	            _alt = this._interp.adaptivePredict(this._input,3,this._ctx);
	        }

	    } catch (re) {
	    	if(re instanceof antlr4.error.RecognitionException) {
		        localctx.exception = re;
		        this._errHandler.reportError(this, re);
		        this._errHandler.recover(this, re);
		    } else {
		    	throw re;
		    }
	    } finally {
	        this.exitRule();
	    }
	    return localctx;
	}



	containerDecl() {
	    let localctx = new ContainerDeclContext(this, this._ctx, this.state);
	    this.enterRule(localctx, 10, VellumParser.RULE_containerDecl);
	    var _la = 0;
	    try {
	        this.enterOuterAlt(localctx, 1);
	        this.state = 72;
	        this.match(VellumParser.T__2);
	        this.state = 73;
	        this.match(VellumParser.ID);
	        this.state = 74;
	        this.match(VellumParser.STRING);
	        this.state = 78;
	        this._errHandler.sync(this);
	        var _alt = this._interp.adaptivePredict(this._input,4,this._ctx)
	        while(_alt!=2 && _alt!=antlr4.atn.ATN.INVALID_ALT_NUMBER) {
	            if(_alt===1) {
	                this.state = 75;
	                this.property(); 
	            }
	            this.state = 80;
	            this._errHandler.sync(this);
	            _alt = this._interp.adaptivePredict(this._input,4,this._ctx);
	        }

	        this.state = 91;
	        this._errHandler.sync(this);
	        _la = this._input.LA(1);
	        if(_la===6) {
	            this.state = 81;
	            this.match(VellumParser.T__5);
	            this.state = 87;
	            this._errHandler.sync(this);
	            _la = this._input.LA(1);
	            while((((_la) & ~0x1f) === 0 && ((1 << _la) & 822083616) !== 0)) {
	                this.state = 85;
	                this._errHandler.sync(this);
	                switch(this._input.LA(1)) {
	                case 5:
	                    this.state = 82;
	                    this.componentDecl();
	                    break;
	                case 24:
	                case 28:
	                    this.state = 83;
	                    this.relationshipDecl();
	                    break;
	                case 29:
	                    this.state = 84;
	                    this.blockPlacement();
	                    break;
	                default:
	                    throw new antlr4.error.NoViableAltException(this);
	                }
	                this.state = 89;
	                this._errHandler.sync(this);
	                _la = this._input.LA(1);
	            }
	            this.state = 90;
	            this.match(VellumParser.T__6);
	        }

	    } catch (re) {
	    	if(re instanceof antlr4.error.RecognitionException) {
		        localctx.exception = re;
		        this._errHandler.reportError(this, re);
		        this._errHandler.recover(this, re);
		    } else {
		    	throw re;
		    }
	    } finally {
	        this.exitRule();
	    }
	    return localctx;
	}



	systemDecl() {
	    let localctx = new SystemDeclContext(this, this._ctx, this.state);
	    this.enterRule(localctx, 12, VellumParser.RULE_systemDecl);
	    var _la = 0;
	    try {
	        this.enterOuterAlt(localctx, 1);
	        this.state = 93;
	        this.match(VellumParser.T__3);
	        this.state = 94;
	        this.match(VellumParser.ID);
	        this.state = 95;
	        this.match(VellumParser.STRING);
	        this.state = 99;
	        this._errHandler.sync(this);
	        var _alt = this._interp.adaptivePredict(this._input,8,this._ctx)
	        while(_alt!=2 && _alt!=antlr4.atn.ATN.INVALID_ALT_NUMBER) {
	            if(_alt===1) {
	                this.state = 96;
	                this.property(); 
	            }
	            this.state = 101;
	            this._errHandler.sync(this);
	            _alt = this._interp.adaptivePredict(this._input,8,this._ctx);
	        }

	        this.state = 112;
	        this._errHandler.sync(this);
	        _la = this._input.LA(1);
	        if(_la===6) {
	            this.state = 102;
	            this.match(VellumParser.T__5);
	            this.state = 108;
	            this._errHandler.sync(this);
	            _la = this._input.LA(1);
	            while((((_la) & ~0x1f) === 0 && ((1 << _la) & 822083592) !== 0)) {
	                this.state = 106;
	                this._errHandler.sync(this);
	                switch(this._input.LA(1)) {
	                case 3:
	                    this.state = 103;
	                    this.containerDecl();
	                    break;
	                case 24:
	                case 28:
	                    this.state = 104;
	                    this.relationshipDecl();
	                    break;
	                case 29:
	                    this.state = 105;
	                    this.blockPlacement();
	                    break;
	                default:
	                    throw new antlr4.error.NoViableAltException(this);
	                }
	                this.state = 110;
	                this._errHandler.sync(this);
	                _la = this._input.LA(1);
	            }
	            this.state = 111;
	            this.match(VellumParser.T__6);
	        }

	    } catch (re) {
	    	if(re instanceof antlr4.error.RecognitionException) {
		        localctx.exception = re;
		        this._errHandler.reportError(this, re);
		        this._errHandler.recover(this, re);
		    } else {
		    	throw re;
		    }
	    } finally {
	        this.exitRule();
	    }
	    return localctx;
	}



	groupDecl() {
	    let localctx = new GroupDeclContext(this, this._ctx, this.state);
	    this.enterRule(localctx, 14, VellumParser.RULE_groupDecl);
	    var _la = 0;
	    try {
	        this.enterOuterAlt(localctx, 1);
	        this.state = 114;
	        this.match(VellumParser.T__7);
	        this.state = 115;
	        this.match(VellumParser.STRING);
	        this.state = 116;
	        this.match(VellumParser.T__5);
	        this.state = 123;
	        this._errHandler.sync(this);
	        _la = this._input.LA(1);
	        while((((_la) & ~0x1f) === 0 && ((1 << _la) & 822083604) !== 0)) {
	            this.state = 121;
	            this._errHandler.sync(this);
	            switch(this._input.LA(1)) {
	            case 2:
	                this.state = 117;
	                this.personDecl();
	                break;
	            case 4:
	                this.state = 118;
	                this.systemDecl();
	                break;
	            case 24:
	            case 28:
	                this.state = 119;
	                this.relationshipDecl();
	                break;
	            case 29:
	                this.state = 120;
	                this.blockPlacement();
	                break;
	            default:
	                throw new antlr4.error.NoViableAltException(this);
	            }
	            this.state = 125;
	            this._errHandler.sync(this);
	            _la = this._input.LA(1);
	        }
	        this.state = 126;
	        this.match(VellumParser.T__6);
	    } catch (re) {
	    	if(re instanceof antlr4.error.RecognitionException) {
		        localctx.exception = re;
		        this._errHandler.reportError(this, re);
		        this._errHandler.recover(this, re);
		    } else {
		    	throw re;
		    }
	    } finally {
	        this.exitRule();
	    }
	    return localctx;
	}



	componentDecl() {
	    let localctx = new ComponentDeclContext(this, this._ctx, this.state);
	    this.enterRule(localctx, 16, VellumParser.RULE_componentDecl);
	    try {
	        this.enterOuterAlt(localctx, 1);
	        this.state = 128;
	        this.match(VellumParser.T__4);
	        this.state = 129;
	        this.match(VellumParser.ID);
	        this.state = 130;
	        this.match(VellumParser.STRING);
	        this.state = 134;
	        this._errHandler.sync(this);
	        var _alt = this._interp.adaptivePredict(this._input,14,this._ctx)
	        while(_alt!=2 && _alt!=antlr4.atn.ATN.INVALID_ALT_NUMBER) {
	            if(_alt===1) {
	                this.state = 131;
	                this.property(); 
	            }
	            this.state = 136;
	            this._errHandler.sync(this);
	            _alt = this._interp.adaptivePredict(this._input,14,this._ctx);
	        }

	    } catch (re) {
	    	if(re instanceof antlr4.error.RecognitionException) {
		        localctx.exception = re;
		        this._errHandler.reportError(this, re);
		        this._errHandler.recover(this, re);
		    } else {
		    	throw re;
		    }
	    } finally {
	        this.exitRule();
	    }
	    return localctx;
	}



	relationshipDecl() {
	    let localctx = new RelationshipDeclContext(this, this._ctx, this.state);
	    this.enterRule(localctx, 18, VellumParser.RULE_relationshipDecl);
	    var _la = 0;
	    try {
	        this.enterOuterAlt(localctx, 1);
	        this.state = 137;
	        localctx.source = this._input.LT(1);
	        _la = this._input.LA(1);
	        if(!(_la===24 || _la===28)) {
	            localctx.source = this._errHandler.recoverInline(this);
	        }
	        else {
	        	this._errHandler.reportMatch(this);
	            this.consume();
	        }
	        this.state = 138;
	        this.match(VellumParser.T__8);
	        this.state = 139;
	        localctx.target = this.match(VellumParser.ID);
	        this.state = 140;
	        this.match(VellumParser.STRING);
	        this.state = 144;
	        this._errHandler.sync(this);
	        var _alt = this._interp.adaptivePredict(this._input,15,this._ctx)
	        while(_alt!=2 && _alt!=antlr4.atn.ATN.INVALID_ALT_NUMBER) {
	            if(_alt===1) {
	                this.state = 141;
	                this.attribute(); 
	            }
	            this.state = 146;
	            this._errHandler.sync(this);
	            _alt = this._interp.adaptivePredict(this._input,15,this._ctx);
	        }

	    } catch (re) {
	    	if(re instanceof antlr4.error.RecognitionException) {
		        localctx.exception = re;
		        this._errHandler.reportError(this, re);
		        this._errHandler.recover(this, re);
		    } else {
		    	throw re;
		    }
	    } finally {
	        this.exitRule();
	    }
	    return localctx;
	}



	blockPlacement() {
	    let localctx = new BlockPlacementContext(this, this._ctx, this.state);
	    this.enterRule(localctx, 20, VellumParser.RULE_blockPlacement);
	    var _la = 0;
	    try {
	        this.enterOuterAlt(localctx, 1);
	        this.state = 147;
	        this.match(VellumParser.PLACED);
	        this.state = 149; 
	        this._errHandler.sync(this);
	        _la = this._input.LA(1);
	        do {
	            this.state = 148;
	            this.placement();
	            this.state = 151; 
	            this._errHandler.sync(this);
	            _la = this._input.LA(1);
	        } while((((_la) & ~0x1f) === 0 && ((1 << _la) & 2095104) !== 0));
	    } catch (re) {
	    	if(re instanceof antlr4.error.RecognitionException) {
		        localctx.exception = re;
		        this._errHandler.reportError(this, re);
		        this._errHandler.recover(this, re);
		    } else {
		    	throw re;
		    }
	    } finally {
	        this.exitRule();
	    }
	    return localctx;
	}



	property() {
	    let localctx = new PropertyContext(this, this._ctx, this.state);
	    this.enterRule(localctx, 22, VellumParser.RULE_property);
	    try {
	        this.state = 155;
	        this._errHandler.sync(this);
	        switch(this._input.LA(1)) {
	        case 24:
	            this.enterOuterAlt(localctx, 1);
	            this.state = 153;
	            this.attribute();
	            break;
	        case 11:
	        case 12:
	        case 13:
	        case 14:
	        case 15:
	        case 16:
	        case 17:
	        case 18:
	        case 19:
	        case 20:
	            this.enterOuterAlt(localctx, 2);
	            this.state = 154;
	            this.placement();
	            break;
	        default:
	            throw new antlr4.error.NoViableAltException(this);
	        }
	    } catch (re) {
	    	if(re instanceof antlr4.error.RecognitionException) {
		        localctx.exception = re;
		        this._errHandler.reportError(this, re);
		        this._errHandler.recover(this, re);
		    } else {
		    	throw re;
		    }
	    } finally {
	        this.exitRule();
	    }
	    return localctx;
	}



	attribute() {
	    let localctx = new AttributeContext(this, this._ctx, this.state);
	    this.enterRule(localctx, 24, VellumParser.RULE_attribute);
	    try {
	        this.enterOuterAlt(localctx, 1);
	        this.state = 157;
	        this.match(VellumParser.ID);
	        this.state = 158;
	        this.match(VellumParser.T__9);
	        this.state = 159;
	        this.value();
	    } catch (re) {
	    	if(re instanceof antlr4.error.RecognitionException) {
		        localctx.exception = re;
		        this._errHandler.reportError(this, re);
		        this._errHandler.recover(this, re);
		    } else {
		    	throw re;
		    }
	    } finally {
	        this.exitRule();
	    }
	    return localctx;
	}



	value() {
	    let localctx = new ValueContext(this, this._ctx, this.state);
	    this.enterRule(localctx, 26, VellumParser.RULE_value);
	    var _la = 0;
	    try {
	        this.enterOuterAlt(localctx, 1);
	        this.state = 161;
	        _la = this._input.LA(1);
	        if(!((((_la) & ~0x1f) === 0 && ((1 << _la) & 62914560) !== 0))) {
	        this._errHandler.recoverInline(this);
	        }
	        else {
	        	this._errHandler.reportMatch(this);
	            this.consume();
	        }
	    } catch (re) {
	    	if(re instanceof antlr4.error.RecognitionException) {
		        localctx.exception = re;
		        this._errHandler.reportError(this, re);
		        this._errHandler.recover(this, re);
		    } else {
		    	throw re;
		    }
	    } finally {
	        this.exitRule();
	    }
	    return localctx;
	}



	placement() {
	    let localctx = new PlacementContext(this, this._ctx, this.state);
	    this.enterRule(localctx, 28, VellumParser.RULE_placement);
	    var _la = 0;
	    try {
	        this.state = 171;
	        this._errHandler.sync(this);
	        switch(this._input.LA(1)) {
	        case 11:
	        case 12:
	        case 13:
	        case 14:
	            this.enterOuterAlt(localctx, 1);
	            this.state = 163;
	            this.direction();
	            this.state = 164;
	            this.match(VellumParser.ID);
	            this.state = 166;
	            this._errHandler.sync(this);
	            _la = this._input.LA(1);
	            if(_la===21) {
	                this.state = 165;
	                this.gap();
	            }

	            break;
	        case 15:
	        case 16:
	        case 17:
	        case 18:
	        case 19:
	        case 20:
	            this.enterOuterAlt(localctx, 2);
	            this.state = 168;
	            this.alignment();
	            this.state = 169;
	            this.match(VellumParser.ID);
	            break;
	        default:
	            throw new antlr4.error.NoViableAltException(this);
	        }
	    } catch (re) {
	    	if(re instanceof antlr4.error.RecognitionException) {
		        localctx.exception = re;
		        this._errHandler.reportError(this, re);
		        this._errHandler.recover(this, re);
		    } else {
		    	throw re;
		    }
	    } finally {
	        this.exitRule();
	    }
	    return localctx;
	}



	direction() {
	    let localctx = new DirectionContext(this, this._ctx, this.state);
	    this.enterRule(localctx, 30, VellumParser.RULE_direction);
	    var _la = 0;
	    try {
	        this.enterOuterAlt(localctx, 1);
	        this.state = 173;
	        _la = this._input.LA(1);
	        if(!((((_la) & ~0x1f) === 0 && ((1 << _la) & 30720) !== 0))) {
	        this._errHandler.recoverInline(this);
	        }
	        else {
	        	this._errHandler.reportMatch(this);
	            this.consume();
	        }
	    } catch (re) {
	    	if(re instanceof antlr4.error.RecognitionException) {
		        localctx.exception = re;
		        this._errHandler.reportError(this, re);
		        this._errHandler.recover(this, re);
		    } else {
		    	throw re;
		    }
	    } finally {
	        this.exitRule();
	    }
	    return localctx;
	}



	alignment() {
	    let localctx = new AlignmentContext(this, this._ctx, this.state);
	    this.enterRule(localctx, 32, VellumParser.RULE_alignment);
	    var _la = 0;
	    try {
	        this.enterOuterAlt(localctx, 1);
	        this.state = 175;
	        _la = this._input.LA(1);
	        if(!((((_la) & ~0x1f) === 0 && ((1 << _la) & 2064384) !== 0))) {
	        this._errHandler.recoverInline(this);
	        }
	        else {
	        	this._errHandler.reportMatch(this);
	            this.consume();
	        }
	    } catch (re) {
	    	if(re instanceof antlr4.error.RecognitionException) {
		        localctx.exception = re;
		        this._errHandler.reportError(this, re);
		        this._errHandler.recover(this, re);
		    } else {
		    	throw re;
		    }
	    } finally {
	        this.exitRule();
	    }
	    return localctx;
	}



	gap() {
	    let localctx = new GapContext(this, this._ctx, this.state);
	    this.enterRule(localctx, 34, VellumParser.RULE_gap);
	    try {
	        this.enterOuterAlt(localctx, 1);
	        this.state = 177;
	        this.match(VellumParser.T__20);
	        this.state = 178;
	        this.match(VellumParser.T__9);
	        this.state = 179;
	        this.match(VellumParser.NUMBER);
	    } catch (re) {
	    	if(re instanceof antlr4.error.RecognitionException) {
		        localctx.exception = re;
		        this._errHandler.reportError(this, re);
		        this._errHandler.recover(this, re);
		    } else {
		    	throw re;
		    }
	    } finally {
	        this.exitRule();
	    }
	    return localctx;
	}


}

VellumParser.EOF = antlr4.Token.EOF;
VellumParser.T__0 = 1;
VellumParser.T__1 = 2;
VellumParser.T__2 = 3;
VellumParser.T__3 = 4;
VellumParser.T__4 = 5;
VellumParser.T__5 = 6;
VellumParser.T__6 = 7;
VellumParser.T__7 = 8;
VellumParser.T__8 = 9;
VellumParser.T__9 = 10;
VellumParser.T__10 = 11;
VellumParser.T__11 = 12;
VellumParser.T__12 = 13;
VellumParser.T__13 = 14;
VellumParser.T__14 = 15;
VellumParser.T__15 = 16;
VellumParser.T__16 = 17;
VellumParser.T__17 = 18;
VellumParser.T__18 = 19;
VellumParser.T__19 = 20;
VellumParser.T__20 = 21;
VellumParser.HEX = 22;
VellumParser.NUMBER = 23;
VellumParser.ID = 24;
VellumParser.STRING = 25;
VellumParser.LINE_COMMENT = 26;
VellumParser.WS = 27;
VellumParser.SOURCE = 28;
VellumParser.PLACED = 29;

VellumParser.RULE_diagram = 0;
VellumParser.RULE_statement = 1;
VellumParser.RULE_themeDecl = 2;
VellumParser.RULE_themeKind = 3;
VellumParser.RULE_personDecl = 4;
VellumParser.RULE_containerDecl = 5;
VellumParser.RULE_systemDecl = 6;
VellumParser.RULE_groupDecl = 7;
VellumParser.RULE_componentDecl = 8;
VellumParser.RULE_relationshipDecl = 9;
VellumParser.RULE_blockPlacement = 10;
VellumParser.RULE_property = 11;
VellumParser.RULE_attribute = 12;
VellumParser.RULE_value = 13;
VellumParser.RULE_placement = 14;
VellumParser.RULE_direction = 15;
VellumParser.RULE_alignment = 16;
VellumParser.RULE_gap = 17;

class DiagramContext extends antlr4.ParserRuleContext {

    constructor(parser, parent, invokingState) {
        if(parent===undefined) {
            parent = null;
        }
        if(invokingState===undefined || invokingState===null) {
            invokingState = -1;
        }
        super(parent, invokingState);
        this.parser = parser;
        this.ruleIndex = VellumParser.RULE_diagram;
    }

	EOF() {
	    return this.getToken(VellumParser.EOF, 0);
	};

	statement = function(i) {
	    if(i===undefined) {
	        i = null;
	    }
	    if(i===null) {
	        return this.getTypedRuleContexts(StatementContext);
	    } else {
	        return this.getTypedRuleContext(StatementContext,i);
	    }
	};

	enterRule(listener) {
	    if(listener instanceof VellumListener ) {
	        listener.enterDiagram(this);
		}
	}

	exitRule(listener) {
	    if(listener instanceof VellumListener ) {
	        listener.exitDiagram(this);
		}
	}


}



class StatementContext extends antlr4.ParserRuleContext {

    constructor(parser, parent, invokingState) {
        if(parent===undefined) {
            parent = null;
        }
        if(invokingState===undefined || invokingState===null) {
            invokingState = -1;
        }
        super(parent, invokingState);
        this.parser = parser;
        this.ruleIndex = VellumParser.RULE_statement;
    }

	themeDecl() {
	    return this.getTypedRuleContext(ThemeDeclContext,0);
	};

	personDecl() {
	    return this.getTypedRuleContext(PersonDeclContext,0);
	};

	containerDecl() {
	    return this.getTypedRuleContext(ContainerDeclContext,0);
	};

	systemDecl() {
	    return this.getTypedRuleContext(SystemDeclContext,0);
	};

	groupDecl() {
	    return this.getTypedRuleContext(GroupDeclContext,0);
	};

	relationshipDecl() {
	    return this.getTypedRuleContext(RelationshipDeclContext,0);
	};

	enterRule(listener) {
	    if(listener instanceof VellumListener ) {
	        listener.enterStatement(this);
		}
	}

	exitRule(listener) {
	    if(listener instanceof VellumListener ) {
	        listener.exitStatement(this);
		}
	}


}



class ThemeDeclContext extends antlr4.ParserRuleContext {

    constructor(parser, parent, invokingState) {
        if(parent===undefined) {
            parent = null;
        }
        if(invokingState===undefined || invokingState===null) {
            invokingState = -1;
        }
        super(parent, invokingState);
        this.parser = parser;
        this.ruleIndex = VellumParser.RULE_themeDecl;
        this.keyword = null;
    }

	themeKind() {
	    return this.getTypedRuleContext(ThemeKindContext,0);
	};

	attribute = function(i) {
	    if(i===undefined) {
	        i = null;
	    }
	    if(i===null) {
	        return this.getTypedRuleContexts(AttributeContext);
	    } else {
	        return this.getTypedRuleContext(AttributeContext,i);
	    }
	};

	enterRule(listener) {
	    if(listener instanceof VellumListener ) {
	        listener.enterThemeDecl(this);
		}
	}

	exitRule(listener) {
	    if(listener instanceof VellumListener ) {
	        listener.exitThemeDecl(this);
		}
	}


}



class ThemeKindContext extends antlr4.ParserRuleContext {

    constructor(parser, parent, invokingState, line) {
        if(parent===undefined) {
            parent = null;
        }
        if(invokingState===undefined || invokingState===null) {
            invokingState = -1;
        }
        super(parent, invokingState);
        this.parser = parser;
        this.ruleIndex = VellumParser.RULE_themeKind;
        this.line = null
        this.kind = null;
        this.line = line || null;
    }

	ID() {
	    return this.getToken(VellumParser.ID, 0);
	};

	enterRule(listener) {
	    if(listener instanceof VellumListener ) {
	        listener.enterThemeKind(this);
		}
	}

	exitRule(listener) {
	    if(listener instanceof VellumListener ) {
	        listener.exitThemeKind(this);
		}
	}


}



class PersonDeclContext extends antlr4.ParserRuleContext {

    constructor(parser, parent, invokingState) {
        if(parent===undefined) {
            parent = null;
        }
        if(invokingState===undefined || invokingState===null) {
            invokingState = -1;
        }
        super(parent, invokingState);
        this.parser = parser;
        this.ruleIndex = VellumParser.RULE_personDecl;
    }

	ID() {
	    return this.getToken(VellumParser.ID, 0);
	};

	STRING() {
	    return this.getToken(VellumParser.STRING, 0);
	};

	property = function(i) {
	    if(i===undefined) {
	        i = null;
	    }
	    if(i===null) {
	        return this.getTypedRuleContexts(PropertyContext);
	    } else {
	        return this.getTypedRuleContext(PropertyContext,i);
	    }
	};

	enterRule(listener) {
	    if(listener instanceof VellumListener ) {
	        listener.enterPersonDecl(this);
		}
	}

	exitRule(listener) {
	    if(listener instanceof VellumListener ) {
	        listener.exitPersonDecl(this);
		}
	}


}



class ContainerDeclContext extends antlr4.ParserRuleContext {

    constructor(parser, parent, invokingState) {
        if(parent===undefined) {
            parent = null;
        }
        if(invokingState===undefined || invokingState===null) {
            invokingState = -1;
        }
        super(parent, invokingState);
        this.parser = parser;
        this.ruleIndex = VellumParser.RULE_containerDecl;
    }

	ID() {
	    return this.getToken(VellumParser.ID, 0);
	};

	STRING() {
	    return this.getToken(VellumParser.STRING, 0);
	};

	property = function(i) {
	    if(i===undefined) {
	        i = null;
	    }
	    if(i===null) {
	        return this.getTypedRuleContexts(PropertyContext);
	    } else {
	        return this.getTypedRuleContext(PropertyContext,i);
	    }
	};

	componentDecl = function(i) {
	    if(i===undefined) {
	        i = null;
	    }
	    if(i===null) {
	        return this.getTypedRuleContexts(ComponentDeclContext);
	    } else {
	        return this.getTypedRuleContext(ComponentDeclContext,i);
	    }
	};

	relationshipDecl = function(i) {
	    if(i===undefined) {
	        i = null;
	    }
	    if(i===null) {
	        return this.getTypedRuleContexts(RelationshipDeclContext);
	    } else {
	        return this.getTypedRuleContext(RelationshipDeclContext,i);
	    }
	};

	blockPlacement = function(i) {
	    if(i===undefined) {
	        i = null;
	    }
	    if(i===null) {
	        return this.getTypedRuleContexts(BlockPlacementContext);
	    } else {
	        return this.getTypedRuleContext(BlockPlacementContext,i);
	    }
	};

	enterRule(listener) {
	    if(listener instanceof VellumListener ) {
	        listener.enterContainerDecl(this);
		}
	}

	exitRule(listener) {
	    if(listener instanceof VellumListener ) {
	        listener.exitContainerDecl(this);
		}
	}


}



class SystemDeclContext extends antlr4.ParserRuleContext {

    constructor(parser, parent, invokingState) {
        if(parent===undefined) {
            parent = null;
        }
        if(invokingState===undefined || invokingState===null) {
            invokingState = -1;
        }
        super(parent, invokingState);
        this.parser = parser;
        this.ruleIndex = VellumParser.RULE_systemDecl;
    }

	ID() {
	    return this.getToken(VellumParser.ID, 0);
	};

	STRING() {
	    return this.getToken(VellumParser.STRING, 0);
	};

	property = function(i) {
	    if(i===undefined) {
	        i = null;
	    }
	    if(i===null) {
	        return this.getTypedRuleContexts(PropertyContext);
	    } else {
	        return this.getTypedRuleContext(PropertyContext,i);
	    }
	};

	containerDecl = function(i) {
	    if(i===undefined) {
	        i = null;
	    }
	    if(i===null) {
	        return this.getTypedRuleContexts(ContainerDeclContext);
	    } else {
	        return this.getTypedRuleContext(ContainerDeclContext,i);
	    }
	};

	relationshipDecl = function(i) {
	    if(i===undefined) {
	        i = null;
	    }
	    if(i===null) {
	        return this.getTypedRuleContexts(RelationshipDeclContext);
	    } else {
	        return this.getTypedRuleContext(RelationshipDeclContext,i);
	    }
	};

	blockPlacement = function(i) {
	    if(i===undefined) {
	        i = null;
	    }
	    if(i===null) {
	        return this.getTypedRuleContexts(BlockPlacementContext);
	    } else {
	        return this.getTypedRuleContext(BlockPlacementContext,i);
	    }
	};

	enterRule(listener) {
	    if(listener instanceof VellumListener ) {
	        listener.enterSystemDecl(this);
		}
	}

	exitRule(listener) {
	    if(listener instanceof VellumListener ) {
	        listener.exitSystemDecl(this);
		}
	}


}



class GroupDeclContext extends antlr4.ParserRuleContext {

    constructor(parser, parent, invokingState) {
        if(parent===undefined) {
            parent = null;
        }
        if(invokingState===undefined || invokingState===null) {
            invokingState = -1;
        }
        super(parent, invokingState);
        this.parser = parser;
        this.ruleIndex = VellumParser.RULE_groupDecl;
    }

	STRING() {
	    return this.getToken(VellumParser.STRING, 0);
	};

	personDecl = function(i) {
	    if(i===undefined) {
	        i = null;
	    }
	    if(i===null) {
	        return this.getTypedRuleContexts(PersonDeclContext);
	    } else {
	        return this.getTypedRuleContext(PersonDeclContext,i);
	    }
	};

	systemDecl = function(i) {
	    if(i===undefined) {
	        i = null;
	    }
	    if(i===null) {
	        return this.getTypedRuleContexts(SystemDeclContext);
	    } else {
	        return this.getTypedRuleContext(SystemDeclContext,i);
	    }
	};

	relationshipDecl = function(i) {
	    if(i===undefined) {
	        i = null;
	    }
	    if(i===null) {
	        return this.getTypedRuleContexts(RelationshipDeclContext);
	    } else {
	        return this.getTypedRuleContext(RelationshipDeclContext,i);
	    }
	};

	blockPlacement = function(i) {
	    if(i===undefined) {
	        i = null;
	    }
	    if(i===null) {
	        return this.getTypedRuleContexts(BlockPlacementContext);
	    } else {
	        return this.getTypedRuleContext(BlockPlacementContext,i);
	    }
	};

	enterRule(listener) {
	    if(listener instanceof VellumListener ) {
	        listener.enterGroupDecl(this);
		}
	}

	exitRule(listener) {
	    if(listener instanceof VellumListener ) {
	        listener.exitGroupDecl(this);
		}
	}


}



class ComponentDeclContext extends antlr4.ParserRuleContext {

    constructor(parser, parent, invokingState) {
        if(parent===undefined) {
            parent = null;
        }
        if(invokingState===undefined || invokingState===null) {
            invokingState = -1;
        }
        super(parent, invokingState);
        this.parser = parser;
        this.ruleIndex = VellumParser.RULE_componentDecl;
    }

	ID() {
	    return this.getToken(VellumParser.ID, 0);
	};

	STRING() {
	    return this.getToken(VellumParser.STRING, 0);
	};

	property = function(i) {
	    if(i===undefined) {
	        i = null;
	    }
	    if(i===null) {
	        return this.getTypedRuleContexts(PropertyContext);
	    } else {
	        return this.getTypedRuleContext(PropertyContext,i);
	    }
	};

	enterRule(listener) {
	    if(listener instanceof VellumListener ) {
	        listener.enterComponentDecl(this);
		}
	}

	exitRule(listener) {
	    if(listener instanceof VellumListener ) {
	        listener.exitComponentDecl(this);
		}
	}


}



class RelationshipDeclContext extends antlr4.ParserRuleContext {

    constructor(parser, parent, invokingState) {
        if(parent===undefined) {
            parent = null;
        }
        if(invokingState===undefined || invokingState===null) {
            invokingState = -1;
        }
        super(parent, invokingState);
        this.parser = parser;
        this.ruleIndex = VellumParser.RULE_relationshipDecl;
        this.source = null;
        this.target = null;
    }

	STRING() {
	    return this.getToken(VellumParser.STRING, 0);
	};

	ID = function(i) {
		if(i===undefined) {
			i = null;
		}
	    if(i===null) {
	        return this.getTokens(VellumParser.ID);
	    } else {
	        return this.getToken(VellumParser.ID, i);
	    }
	};


	SOURCE() {
	    return this.getToken(VellumParser.SOURCE, 0);
	};

	attribute = function(i) {
	    if(i===undefined) {
	        i = null;
	    }
	    if(i===null) {
	        return this.getTypedRuleContexts(AttributeContext);
	    } else {
	        return this.getTypedRuleContext(AttributeContext,i);
	    }
	};

	enterRule(listener) {
	    if(listener instanceof VellumListener ) {
	        listener.enterRelationshipDecl(this);
		}
	}

	exitRule(listener) {
	    if(listener instanceof VellumListener ) {
	        listener.exitRelationshipDecl(this);
		}
	}


}



class BlockPlacementContext extends antlr4.ParserRuleContext {

    constructor(parser, parent, invokingState) {
        if(parent===undefined) {
            parent = null;
        }
        if(invokingState===undefined || invokingState===null) {
            invokingState = -1;
        }
        super(parent, invokingState);
        this.parser = parser;
        this.ruleIndex = VellumParser.RULE_blockPlacement;
    }

	PLACED() {
	    return this.getToken(VellumParser.PLACED, 0);
	};

	placement = function(i) {
	    if(i===undefined) {
	        i = null;
	    }
	    if(i===null) {
	        return this.getTypedRuleContexts(PlacementContext);
	    } else {
	        return this.getTypedRuleContext(PlacementContext,i);
	    }
	};

	enterRule(listener) {
	    if(listener instanceof VellumListener ) {
	        listener.enterBlockPlacement(this);
		}
	}

	exitRule(listener) {
	    if(listener instanceof VellumListener ) {
	        listener.exitBlockPlacement(this);
		}
	}


}



class PropertyContext extends antlr4.ParserRuleContext {

    constructor(parser, parent, invokingState) {
        if(parent===undefined) {
            parent = null;
        }
        if(invokingState===undefined || invokingState===null) {
            invokingState = -1;
        }
        super(parent, invokingState);
        this.parser = parser;
        this.ruleIndex = VellumParser.RULE_property;
    }

	attribute() {
	    return this.getTypedRuleContext(AttributeContext,0);
	};

	placement() {
	    return this.getTypedRuleContext(PlacementContext,0);
	};

	enterRule(listener) {
	    if(listener instanceof VellumListener ) {
	        listener.enterProperty(this);
		}
	}

	exitRule(listener) {
	    if(listener instanceof VellumListener ) {
	        listener.exitProperty(this);
		}
	}


}



class AttributeContext extends antlr4.ParserRuleContext {

    constructor(parser, parent, invokingState) {
        if(parent===undefined) {
            parent = null;
        }
        if(invokingState===undefined || invokingState===null) {
            invokingState = -1;
        }
        super(parent, invokingState);
        this.parser = parser;
        this.ruleIndex = VellumParser.RULE_attribute;
    }

	ID() {
	    return this.getToken(VellumParser.ID, 0);
	};

	value() {
	    return this.getTypedRuleContext(ValueContext,0);
	};

	enterRule(listener) {
	    if(listener instanceof VellumListener ) {
	        listener.enterAttribute(this);
		}
	}

	exitRule(listener) {
	    if(listener instanceof VellumListener ) {
	        listener.exitAttribute(this);
		}
	}


}



class ValueContext extends antlr4.ParserRuleContext {

    constructor(parser, parent, invokingState) {
        if(parent===undefined) {
            parent = null;
        }
        if(invokingState===undefined || invokingState===null) {
            invokingState = -1;
        }
        super(parent, invokingState);
        this.parser = parser;
        this.ruleIndex = VellumParser.RULE_value;
    }

	STRING() {
	    return this.getToken(VellumParser.STRING, 0);
	};

	ID() {
	    return this.getToken(VellumParser.ID, 0);
	};

	NUMBER() {
	    return this.getToken(VellumParser.NUMBER, 0);
	};

	HEX() {
	    return this.getToken(VellumParser.HEX, 0);
	};

	enterRule(listener) {
	    if(listener instanceof VellumListener ) {
	        listener.enterValue(this);
		}
	}

	exitRule(listener) {
	    if(listener instanceof VellumListener ) {
	        listener.exitValue(this);
		}
	}


}



class PlacementContext extends antlr4.ParserRuleContext {

    constructor(parser, parent, invokingState) {
        if(parent===undefined) {
            parent = null;
        }
        if(invokingState===undefined || invokingState===null) {
            invokingState = -1;
        }
        super(parent, invokingState);
        this.parser = parser;
        this.ruleIndex = VellumParser.RULE_placement;
    }

	direction() {
	    return this.getTypedRuleContext(DirectionContext,0);
	};

	ID() {
	    return this.getToken(VellumParser.ID, 0);
	};

	gap() {
	    return this.getTypedRuleContext(GapContext,0);
	};

	alignment() {
	    return this.getTypedRuleContext(AlignmentContext,0);
	};

	enterRule(listener) {
	    if(listener instanceof VellumListener ) {
	        listener.enterPlacement(this);
		}
	}

	exitRule(listener) {
	    if(listener instanceof VellumListener ) {
	        listener.exitPlacement(this);
		}
	}


}



class DirectionContext extends antlr4.ParserRuleContext {

    constructor(parser, parent, invokingState) {
        if(parent===undefined) {
            parent = null;
        }
        if(invokingState===undefined || invokingState===null) {
            invokingState = -1;
        }
        super(parent, invokingState);
        this.parser = parser;
        this.ruleIndex = VellumParser.RULE_direction;
    }


	enterRule(listener) {
	    if(listener instanceof VellumListener ) {
	        listener.enterDirection(this);
		}
	}

	exitRule(listener) {
	    if(listener instanceof VellumListener ) {
	        listener.exitDirection(this);
		}
	}


}



class AlignmentContext extends antlr4.ParserRuleContext {

    constructor(parser, parent, invokingState) {
        if(parent===undefined) {
            parent = null;
        }
        if(invokingState===undefined || invokingState===null) {
            invokingState = -1;
        }
        super(parent, invokingState);
        this.parser = parser;
        this.ruleIndex = VellumParser.RULE_alignment;
    }


	enterRule(listener) {
	    if(listener instanceof VellumListener ) {
	        listener.enterAlignment(this);
		}
	}

	exitRule(listener) {
	    if(listener instanceof VellumListener ) {
	        listener.exitAlignment(this);
		}
	}


}



class GapContext extends antlr4.ParserRuleContext {

    constructor(parser, parent, invokingState) {
        if(parent===undefined) {
            parent = null;
        }
        if(invokingState===undefined || invokingState===null) {
            invokingState = -1;
        }
        super(parent, invokingState);
        this.parser = parser;
        this.ruleIndex = VellumParser.RULE_gap;
    }

	NUMBER() {
	    return this.getToken(VellumParser.NUMBER, 0);
	};

	enterRule(listener) {
	    if(listener instanceof VellumListener ) {
	        listener.enterGap(this);
		}
	}

	exitRule(listener) {
	    if(listener instanceof VellumListener ) {
	        listener.exitGap(this);
		}
	}


}




VellumParser.DiagramContext = DiagramContext; 
VellumParser.StatementContext = StatementContext; 
VellumParser.ThemeDeclContext = ThemeDeclContext; 
VellumParser.ThemeKindContext = ThemeKindContext; 
VellumParser.PersonDeclContext = PersonDeclContext; 
VellumParser.ContainerDeclContext = ContainerDeclContext; 
VellumParser.SystemDeclContext = SystemDeclContext; 
VellumParser.GroupDeclContext = GroupDeclContext; 
VellumParser.ComponentDeclContext = ComponentDeclContext; 
VellumParser.RelationshipDeclContext = RelationshipDeclContext; 
VellumParser.BlockPlacementContext = BlockPlacementContext; 
VellumParser.PropertyContext = PropertyContext; 
VellumParser.AttributeContext = AttributeContext; 
VellumParser.ValueContext = ValueContext; 
VellumParser.PlacementContext = PlacementContext; 
VellumParser.DirectionContext = DirectionContext; 
VellumParser.AlignmentContext = AlignmentContext; 
VellumParser.GapContext = GapContext; 
