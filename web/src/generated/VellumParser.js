// Generated from Vellum.g4 by ANTLR 4.13.2
// jshint ignore: start
import antlr4 from 'antlr4';
import VellumListener from './VellumListener.js';
const serializedATN = [4,1,32,239,2,0,7,0,2,1,7,1,2,2,7,2,2,3,7,3,2,4,7,
4,2,5,7,5,2,6,7,6,2,7,7,7,2,8,7,8,2,9,7,9,2,10,7,10,2,11,7,11,2,12,7,12,
2,13,7,13,2,14,7,14,2,15,7,15,2,16,7,16,2,17,7,17,2,18,7,18,2,19,7,19,2,
20,7,20,2,21,7,21,2,22,7,22,2,23,7,23,1,0,5,0,50,8,0,10,0,12,0,53,9,0,1,
0,1,0,1,1,1,1,1,1,1,1,1,1,1,1,1,1,3,1,64,8,1,1,2,1,2,1,2,5,2,69,8,2,10,2,
12,2,72,9,2,1,3,1,3,1,3,1,4,1,4,1,4,1,4,5,4,81,8,4,10,4,12,4,84,9,4,1,5,
1,5,1,5,1,5,5,5,90,8,5,10,5,12,5,93,9,5,1,5,1,5,1,5,1,5,5,5,99,8,5,10,5,
12,5,102,9,5,1,5,3,5,105,8,5,1,6,1,6,1,6,1,6,5,6,111,8,6,10,6,12,6,114,9,
6,1,6,1,6,1,6,1,6,5,6,120,8,6,10,6,12,6,123,9,6,1,6,3,6,126,8,6,1,7,1,7,
1,7,1,7,1,7,1,7,1,7,5,7,135,8,7,10,7,12,7,138,9,7,1,7,1,7,1,8,1,8,1,8,1,
8,5,8,146,8,8,10,8,12,8,149,9,8,1,9,1,9,1,9,1,9,1,9,5,9,156,8,9,10,9,12,
9,159,9,9,1,10,1,10,1,10,3,10,164,8,10,1,10,1,10,5,10,168,8,10,10,10,12,
10,171,9,10,1,10,3,10,174,8,10,1,11,1,11,1,11,1,12,1,12,1,12,3,12,182,8,
12,1,13,1,13,4,13,186,8,13,11,13,12,13,187,1,14,1,14,4,14,192,8,14,11,14,
12,14,193,1,15,1,15,1,15,1,16,1,16,1,16,1,16,3,16,203,8,16,1,16,5,16,206,
8,16,10,16,12,16,209,9,16,1,17,1,17,3,17,213,8,17,1,18,1,18,1,18,1,18,1,
19,1,19,1,20,1,20,1,20,3,20,224,8,20,1,20,1,20,1,20,3,20,229,8,20,1,21,1,
21,1,22,1,22,1,23,1,23,1,23,1,23,1,23,0,0,24,0,2,4,6,8,10,12,14,16,18,20,
22,24,26,28,30,32,34,36,38,40,42,44,46,0,6,2,0,2,5,26,26,2,0,26,26,30,30,
2,0,3,5,26,26,1,0,24,27,1,0,13,16,1,0,17,22,251,0,51,1,0,0,0,2,63,1,0,0,
0,4,65,1,0,0,0,6,73,1,0,0,0,8,76,1,0,0,0,10,85,1,0,0,0,12,106,1,0,0,0,14,
127,1,0,0,0,16,141,1,0,0,0,18,150,1,0,0,0,20,160,1,0,0,0,22,175,1,0,0,0,
24,181,1,0,0,0,26,183,1,0,0,0,28,189,1,0,0,0,30,195,1,0,0,0,32,198,1,0,0,
0,34,212,1,0,0,0,36,214,1,0,0,0,38,218,1,0,0,0,40,228,1,0,0,0,42,230,1,0,
0,0,44,232,1,0,0,0,46,234,1,0,0,0,48,50,3,2,1,0,49,48,1,0,0,0,50,53,1,0,
0,0,51,49,1,0,0,0,51,52,1,0,0,0,52,54,1,0,0,0,53,51,1,0,0,0,54,55,5,0,0,
1,55,1,1,0,0,0,56,64,3,4,2,0,57,64,3,8,4,0,58,64,3,10,5,0,59,64,3,12,6,0,
60,64,3,14,7,0,61,64,3,18,9,0,62,64,3,20,10,0,63,56,1,0,0,0,63,57,1,0,0,
0,63,58,1,0,0,0,63,59,1,0,0,0,63,60,1,0,0,0,63,61,1,0,0,0,63,62,1,0,0,0,
64,3,1,0,0,0,65,66,5,1,0,0,66,70,3,6,3,0,67,69,3,36,18,0,68,67,1,0,0,0,69,
72,1,0,0,0,70,68,1,0,0,0,70,71,1,0,0,0,71,5,1,0,0,0,72,70,1,0,0,0,73,74,
4,3,0,1,74,75,7,0,0,0,75,7,1,0,0,0,76,77,5,2,0,0,77,78,5,26,0,0,78,82,5,
27,0,0,79,81,3,34,17,0,80,79,1,0,0,0,81,84,1,0,0,0,82,80,1,0,0,0,82,83,1,
0,0,0,83,9,1,0,0,0,84,82,1,0,0,0,85,86,5,3,0,0,86,87,5,26,0,0,87,91,5,27,
0,0,88,90,3,34,17,0,89,88,1,0,0,0,90,93,1,0,0,0,91,89,1,0,0,0,91,92,1,0,
0,0,92,104,1,0,0,0,93,91,1,0,0,0,94,100,5,6,0,0,95,99,3,16,8,0,96,99,3,18,
9,0,97,99,3,28,14,0,98,95,1,0,0,0,98,96,1,0,0,0,98,97,1,0,0,0,99,102,1,0,
0,0,100,98,1,0,0,0,100,101,1,0,0,0,101,103,1,0,0,0,102,100,1,0,0,0,103,105,
5,7,0,0,104,94,1,0,0,0,104,105,1,0,0,0,105,11,1,0,0,0,106,107,5,4,0,0,107,
108,5,26,0,0,108,112,5,27,0,0,109,111,3,34,17,0,110,109,1,0,0,0,111,114,
1,0,0,0,112,110,1,0,0,0,112,113,1,0,0,0,113,125,1,0,0,0,114,112,1,0,0,0,
115,121,5,6,0,0,116,120,3,10,5,0,117,120,3,18,9,0,118,120,3,28,14,0,119,
116,1,0,0,0,119,117,1,0,0,0,119,118,1,0,0,0,120,123,1,0,0,0,121,119,1,0,
0,0,121,122,1,0,0,0,122,124,1,0,0,0,123,121,1,0,0,0,124,126,5,7,0,0,125,
115,1,0,0,0,125,126,1,0,0,0,126,13,1,0,0,0,127,128,5,8,0,0,128,129,5,27,
0,0,129,136,5,6,0,0,130,135,3,8,4,0,131,135,3,12,6,0,132,135,3,18,9,0,133,
135,3,28,14,0,134,130,1,0,0,0,134,131,1,0,0,0,134,132,1,0,0,0,134,133,1,
0,0,0,135,138,1,0,0,0,136,134,1,0,0,0,136,137,1,0,0,0,137,139,1,0,0,0,138,
136,1,0,0,0,139,140,5,7,0,0,140,15,1,0,0,0,141,142,5,5,0,0,142,143,5,26,
0,0,143,147,5,27,0,0,144,146,3,34,17,0,145,144,1,0,0,0,146,149,1,0,0,0,147,
145,1,0,0,0,147,148,1,0,0,0,148,17,1,0,0,0,149,147,1,0,0,0,150,151,7,1,0,
0,151,152,5,9,0,0,152,153,5,26,0,0,153,157,5,27,0,0,154,156,3,36,18,0,155,
154,1,0,0,0,156,159,1,0,0,0,157,155,1,0,0,0,157,158,1,0,0,0,158,19,1,0,0,
0,159,157,1,0,0,0,160,161,5,10,0,0,161,163,3,22,11,0,162,164,5,31,0,0,163,
162,1,0,0,0,163,164,1,0,0,0,164,173,1,0,0,0,165,169,5,6,0,0,166,168,3,24,
12,0,167,166,1,0,0,0,168,171,1,0,0,0,169,167,1,0,0,0,169,170,1,0,0,0,170,
172,1,0,0,0,171,169,1,0,0,0,172,174,5,7,0,0,173,165,1,0,0,0,173,174,1,0,
0,0,174,21,1,0,0,0,175,176,4,11,1,1,176,177,7,2,0,0,177,23,1,0,0,0,178,182,
3,26,13,0,179,182,3,30,15,0,180,182,3,32,16,0,181,178,1,0,0,0,181,179,1,
0,0,0,181,180,1,0,0,0,182,25,1,0,0,0,183,185,5,26,0,0,184,186,3,40,20,0,
185,184,1,0,0,0,186,187,1,0,0,0,187,185,1,0,0,0,187,188,1,0,0,0,188,27,1,
0,0,0,189,191,5,32,0,0,190,192,3,40,20,0,191,190,1,0,0,0,192,193,1,0,0,0,
193,191,1,0,0,0,193,194,1,0,0,0,194,29,1,0,0,0,195,196,5,11,0,0,196,197,
5,26,0,0,197,31,1,0,0,0,198,199,7,1,0,0,199,200,5,9,0,0,200,202,5,26,0,0,
201,203,5,27,0,0,202,201,1,0,0,0,202,203,1,0,0,0,203,207,1,0,0,0,204,206,
3,36,18,0,205,204,1,0,0,0,206,209,1,0,0,0,207,205,1,0,0,0,207,208,1,0,0,
0,208,33,1,0,0,0,209,207,1,0,0,0,210,213,3,36,18,0,211,213,3,40,20,0,212,
210,1,0,0,0,212,211,1,0,0,0,213,35,1,0,0,0,214,215,5,26,0,0,215,216,5,12,
0,0,216,217,3,38,19,0,217,37,1,0,0,0,218,219,7,3,0,0,219,39,1,0,0,0,220,
221,3,42,21,0,221,223,5,26,0,0,222,224,3,46,23,0,223,222,1,0,0,0,223,224,
1,0,0,0,224,229,1,0,0,0,225,226,3,44,22,0,226,227,5,26,0,0,227,229,1,0,0,
0,228,220,1,0,0,0,228,225,1,0,0,0,229,41,1,0,0,0,230,231,7,4,0,0,231,43,
1,0,0,0,232,233,7,5,0,0,233,45,1,0,0,0,234,235,5,23,0,0,235,236,5,12,0,0,
236,237,5,25,0,0,237,47,1,0,0,0,27,51,63,70,82,91,98,100,104,112,119,121,
125,134,136,147,157,163,169,173,181,187,193,202,207,212,223,228];


const atn = new antlr4.atn.ATNDeserializer().deserialize(serializedATN);

const decisionsToDFA = atn.decisionToState.map( (ds, index) => new antlr4.dfa.DFA(ds, index) );

const sharedContextCache = new antlr4.atn.PredictionContextCache();

export default class VellumParser extends antlr4.Parser {

    static grammarFileName = "Vellum.g4";
    static literalNames = [ null, "'theme'", "'person'", "'container'", 
                            "'system'", "'component'", "'{'", "'}'", "'group'", 
                            "'->'", "'view'", "'hide'", "'='", "'right-of'", 
                            "'left-of'", "'above'", "'below'", "'align-left'", 
                            "'align-right'", "'align-center'", "'align-top'", 
                            "'align-bottom'", "'align-middle'", "'gap'" ];
    static symbolicNames = [ null, null, null, null, null, null, null, null, 
                             null, null, null, null, null, null, null, null, 
                             null, null, null, null, null, null, null, null, 
                             "HEX", "NUMBER", "ID", "STRING", "LINE_COMMENT", 
                             "WS", "SOURCE", "SCOPE", "PLACED" ];
    static ruleNames = [ "diagram", "statement", "themeDecl", "themeKind", 
                         "personDecl", "containerDecl", "systemDecl", "groupDecl", 
                         "componentDecl", "relationshipDecl", "viewDecl", 
                         "viewKind", "viewLine", "viewPlacement", "blockPlacement", 
                         "viewHide", "viewSides", "property", "attribute", 
                         "value", "placement", "direction", "alignment", 
                         "gap" ];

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
    	case 11:
    	    		return this.viewKind_sempred(localctx, predIndex);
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

    viewKind_sempred(localctx, predIndex) {
    	switch(predIndex) {
    		case 1:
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
	        this.state = 51;
	        this._errHandler.sync(this);
	        _la = this._input.LA(1);
	        while((((_la) & ~0x1f) === 0 && ((1 << _la) & 1140851998) !== 0)) {
	            this.state = 48;
	            this.statement();
	            this.state = 53;
	            this._errHandler.sync(this);
	            _la = this._input.LA(1);
	        }
	        this.state = 54;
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
	        this.state = 63;
	        this._errHandler.sync(this);
	        switch(this._input.LA(1)) {
	        case 1:
	            this.enterOuterAlt(localctx, 1);
	            this.state = 56;
	            this.themeDecl();
	            break;
	        case 2:
	            this.enterOuterAlt(localctx, 2);
	            this.state = 57;
	            this.personDecl();
	            break;
	        case 3:
	            this.enterOuterAlt(localctx, 3);
	            this.state = 58;
	            this.containerDecl();
	            break;
	        case 4:
	            this.enterOuterAlt(localctx, 4);
	            this.state = 59;
	            this.systemDecl();
	            break;
	        case 8:
	            this.enterOuterAlt(localctx, 5);
	            this.state = 60;
	            this.groupDecl();
	            break;
	        case 26:
	        case 30:
	            this.enterOuterAlt(localctx, 6);
	            this.state = 61;
	            this.relationshipDecl();
	            break;
	        case 10:
	            this.enterOuterAlt(localctx, 7);
	            this.state = 62;
	            this.viewDecl();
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
	        this.state = 65;
	        localctx.keyword = this.match(VellumParser.T__0);
	        this.state = 66;
	        this.themeKind((localctx.keyword == null ? 0 : localctx.keyword.line));
	        this.state = 70;
	        this._errHandler.sync(this);
	        var _alt = this._interp.adaptivePredict(this._input,2,this._ctx)
	        while(_alt!=2 && _alt!=antlr4.atn.ATN.INVALID_ALT_NUMBER) {
	            if(_alt===1) {
	                this.state = 67;
	                this.attribute(); 
	            }
	            this.state = 72;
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
	        this.state = 73;
	        if (!( localctx.start.line == localctx.line)) {
	            throw new antlr4.error.FailedPredicateException(this, "$start.line == $line");
	        }
	        this.state = 74;
	        localctx.kind = this._input.LT(1);
	        _la = this._input.LA(1);
	        if(!((((_la) & ~0x1f) === 0 && ((1 << _la) & 67108924) !== 0))) {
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
	        this.state = 76;
	        this.match(VellumParser.T__1);
	        this.state = 77;
	        this.match(VellumParser.ID);
	        this.state = 78;
	        this.match(VellumParser.STRING);
	        this.state = 82;
	        this._errHandler.sync(this);
	        var _alt = this._interp.adaptivePredict(this._input,3,this._ctx)
	        while(_alt!=2 && _alt!=antlr4.atn.ATN.INVALID_ALT_NUMBER) {
	            if(_alt===1) {
	                this.state = 79;
	                this.property(); 
	            }
	            this.state = 84;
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
	        this.state = 85;
	        this.match(VellumParser.T__2);
	        this.state = 86;
	        this.match(VellumParser.ID);
	        this.state = 87;
	        this.match(VellumParser.STRING);
	        this.state = 91;
	        this._errHandler.sync(this);
	        var _alt = this._interp.adaptivePredict(this._input,4,this._ctx)
	        while(_alt!=2 && _alt!=antlr4.atn.ATN.INVALID_ALT_NUMBER) {
	            if(_alt===1) {
	                this.state = 88;
	                this.property(); 
	            }
	            this.state = 93;
	            this._errHandler.sync(this);
	            _alt = this._interp.adaptivePredict(this._input,4,this._ctx);
	        }

	        this.state = 104;
	        this._errHandler.sync(this);
	        _la = this._input.LA(1);
	        if(_la===6) {
	            this.state = 94;
	            this.match(VellumParser.T__5);
	            this.state = 100;
	            this._errHandler.sync(this);
	            _la = this._input.LA(1);
	            while(((((_la - 5)) & ~0x1f) === 0 && ((1 << (_la - 5)) & 169869313) !== 0)) {
	                this.state = 98;
	                this._errHandler.sync(this);
	                switch(this._input.LA(1)) {
	                case 5:
	                    this.state = 95;
	                    this.componentDecl();
	                    break;
	                case 26:
	                case 30:
	                    this.state = 96;
	                    this.relationshipDecl();
	                    break;
	                case 32:
	                    this.state = 97;
	                    this.blockPlacement();
	                    break;
	                default:
	                    throw new antlr4.error.NoViableAltException(this);
	                }
	                this.state = 102;
	                this._errHandler.sync(this);
	                _la = this._input.LA(1);
	            }
	            this.state = 103;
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
	        this.state = 106;
	        this.match(VellumParser.T__3);
	        this.state = 107;
	        this.match(VellumParser.ID);
	        this.state = 108;
	        this.match(VellumParser.STRING);
	        this.state = 112;
	        this._errHandler.sync(this);
	        var _alt = this._interp.adaptivePredict(this._input,8,this._ctx)
	        while(_alt!=2 && _alt!=antlr4.atn.ATN.INVALID_ALT_NUMBER) {
	            if(_alt===1) {
	                this.state = 109;
	                this.property(); 
	            }
	            this.state = 114;
	            this._errHandler.sync(this);
	            _alt = this._interp.adaptivePredict(this._input,8,this._ctx);
	        }

	        this.state = 125;
	        this._errHandler.sync(this);
	        _la = this._input.LA(1);
	        if(_la===6) {
	            this.state = 115;
	            this.match(VellumParser.T__5);
	            this.state = 121;
	            this._errHandler.sync(this);
	            _la = this._input.LA(1);
	            while(((((_la - 3)) & ~0x1f) === 0 && ((1 << (_la - 3)) & 679477249) !== 0)) {
	                this.state = 119;
	                this._errHandler.sync(this);
	                switch(this._input.LA(1)) {
	                case 3:
	                    this.state = 116;
	                    this.containerDecl();
	                    break;
	                case 26:
	                case 30:
	                    this.state = 117;
	                    this.relationshipDecl();
	                    break;
	                case 32:
	                    this.state = 118;
	                    this.blockPlacement();
	                    break;
	                default:
	                    throw new antlr4.error.NoViableAltException(this);
	                }
	                this.state = 123;
	                this._errHandler.sync(this);
	                _la = this._input.LA(1);
	            }
	            this.state = 124;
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
	        this.state = 127;
	        this.match(VellumParser.T__7);
	        this.state = 128;
	        this.match(VellumParser.STRING);
	        this.state = 129;
	        this.match(VellumParser.T__5);
	        this.state = 136;
	        this._errHandler.sync(this);
	        _la = this._input.LA(1);
	        while(((((_la - 2)) & ~0x1f) === 0 && ((1 << (_la - 2)) & 1358954501) !== 0)) {
	            this.state = 134;
	            this._errHandler.sync(this);
	            switch(this._input.LA(1)) {
	            case 2:
	                this.state = 130;
	                this.personDecl();
	                break;
	            case 4:
	                this.state = 131;
	                this.systemDecl();
	                break;
	            case 26:
	            case 30:
	                this.state = 132;
	                this.relationshipDecl();
	                break;
	            case 32:
	                this.state = 133;
	                this.blockPlacement();
	                break;
	            default:
	                throw new antlr4.error.NoViableAltException(this);
	            }
	            this.state = 138;
	            this._errHandler.sync(this);
	            _la = this._input.LA(1);
	        }
	        this.state = 139;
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
	        this.state = 141;
	        this.match(VellumParser.T__4);
	        this.state = 142;
	        this.match(VellumParser.ID);
	        this.state = 143;
	        this.match(VellumParser.STRING);
	        this.state = 147;
	        this._errHandler.sync(this);
	        var _alt = this._interp.adaptivePredict(this._input,14,this._ctx)
	        while(_alt!=2 && _alt!=antlr4.atn.ATN.INVALID_ALT_NUMBER) {
	            if(_alt===1) {
	                this.state = 144;
	                this.property(); 
	            }
	            this.state = 149;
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
	        this.state = 150;
	        localctx.source = this._input.LT(1);
	        _la = this._input.LA(1);
	        if(!(_la===26 || _la===30)) {
	            localctx.source = this._errHandler.recoverInline(this);
	        }
	        else {
	        	this._errHandler.reportMatch(this);
	            this.consume();
	        }
	        this.state = 151;
	        this.match(VellumParser.T__8);
	        this.state = 152;
	        localctx.target = this.match(VellumParser.ID);
	        this.state = 153;
	        this.match(VellumParser.STRING);
	        this.state = 157;
	        this._errHandler.sync(this);
	        var _alt = this._interp.adaptivePredict(this._input,15,this._ctx)
	        while(_alt!=2 && _alt!=antlr4.atn.ATN.INVALID_ALT_NUMBER) {
	            if(_alt===1) {
	                this.state = 154;
	                this.attribute(); 
	            }
	            this.state = 159;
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



	viewDecl() {
	    let localctx = new ViewDeclContext(this, this._ctx, this.state);
	    this.enterRule(localctx, 20, VellumParser.RULE_viewDecl);
	    var _la = 0;
	    try {
	        this.enterOuterAlt(localctx, 1);
	        this.state = 160;
	        localctx.keyword = this.match(VellumParser.T__9);
	        this.state = 161;
	        this.viewKind((localctx.keyword == null ? 0 : localctx.keyword.line));
	        this.state = 163;
	        this._errHandler.sync(this);
	        _la = this._input.LA(1);
	        if(_la===31) {
	            this.state = 162;
	            this.match(VellumParser.SCOPE);
	        }

	        this.state = 173;
	        this._errHandler.sync(this);
	        _la = this._input.LA(1);
	        if(_la===6) {
	            this.state = 165;
	            this.match(VellumParser.T__5);
	            this.state = 169;
	            this._errHandler.sync(this);
	            _la = this._input.LA(1);
	            while((((_la) & ~0x1f) === 0 && ((1 << _la) & 1140852736) !== 0)) {
	                this.state = 166;
	                this.viewLine();
	                this.state = 171;
	                this._errHandler.sync(this);
	                _la = this._input.LA(1);
	            }
	            this.state = 172;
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



	viewKind(line) {
	    let localctx = new ViewKindContext(this, this._ctx, this.state, line);
	    this.enterRule(localctx, 22, VellumParser.RULE_viewKind);
	    var _la = 0;
	    try {
	        this.enterOuterAlt(localctx, 1);
	        this.state = 175;
	        if (!( localctx.start.line == localctx.line)) {
	            throw new antlr4.error.FailedPredicateException(this, "$start.line == $line");
	        }
	        this.state = 176;
	        localctx.kind = this._input.LT(1);
	        _la = this._input.LA(1);
	        if(!((((_la) & ~0x1f) === 0 && ((1 << _la) & 67108920) !== 0))) {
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



	viewLine() {
	    let localctx = new ViewLineContext(this, this._ctx, this.state);
	    this.enterRule(localctx, 24, VellumParser.RULE_viewLine);
	    try {
	        this.state = 181;
	        this._errHandler.sync(this);
	        var la_ = this._interp.adaptivePredict(this._input,19,this._ctx);
	        switch(la_) {
	        case 1:
	            this.enterOuterAlt(localctx, 1);
	            this.state = 178;
	            this.viewPlacement();
	            break;

	        case 2:
	            this.enterOuterAlt(localctx, 2);
	            this.state = 179;
	            this.viewHide();
	            break;

	        case 3:
	            this.enterOuterAlt(localctx, 3);
	            this.state = 180;
	            this.viewSides();
	            break;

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



	viewPlacement() {
	    let localctx = new ViewPlacementContext(this, this._ctx, this.state);
	    this.enterRule(localctx, 26, VellumParser.RULE_viewPlacement);
	    var _la = 0;
	    try {
	        this.enterOuterAlt(localctx, 1);
	        this.state = 183;
	        this.match(VellumParser.ID);
	        this.state = 185; 
	        this._errHandler.sync(this);
	        _la = this._input.LA(1);
	        do {
	            this.state = 184;
	            this.placement();
	            this.state = 187; 
	            this._errHandler.sync(this);
	            _la = this._input.LA(1);
	        } while((((_la) & ~0x1f) === 0 && ((1 << _la) & 8380416) !== 0));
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
	    this.enterRule(localctx, 28, VellumParser.RULE_blockPlacement);
	    var _la = 0;
	    try {
	        this.enterOuterAlt(localctx, 1);
	        this.state = 189;
	        this.match(VellumParser.PLACED);
	        this.state = 191; 
	        this._errHandler.sync(this);
	        _la = this._input.LA(1);
	        do {
	            this.state = 190;
	            this.placement();
	            this.state = 193; 
	            this._errHandler.sync(this);
	            _la = this._input.LA(1);
	        } while((((_la) & ~0x1f) === 0 && ((1 << _la) & 8380416) !== 0));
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



	viewHide() {
	    let localctx = new ViewHideContext(this, this._ctx, this.state);
	    this.enterRule(localctx, 30, VellumParser.RULE_viewHide);
	    try {
	        this.enterOuterAlt(localctx, 1);
	        this.state = 195;
	        this.match(VellumParser.T__10);
	        this.state = 196;
	        this.match(VellumParser.ID);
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



	viewSides() {
	    let localctx = new ViewSidesContext(this, this._ctx, this.state);
	    this.enterRule(localctx, 32, VellumParser.RULE_viewSides);
	    var _la = 0;
	    try {
	        this.enterOuterAlt(localctx, 1);
	        this.state = 198;
	        localctx.source = this._input.LT(1);
	        _la = this._input.LA(1);
	        if(!(_la===26 || _la===30)) {
	            localctx.source = this._errHandler.recoverInline(this);
	        }
	        else {
	        	this._errHandler.reportMatch(this);
	            this.consume();
	        }
	        this.state = 199;
	        this.match(VellumParser.T__8);
	        this.state = 200;
	        localctx.target = this.match(VellumParser.ID);
	        this.state = 202;
	        this._errHandler.sync(this);
	        _la = this._input.LA(1);
	        if(_la===27) {
	            this.state = 201;
	            this.match(VellumParser.STRING);
	        }

	        this.state = 207;
	        this._errHandler.sync(this);
	        var _alt = this._interp.adaptivePredict(this._input,23,this._ctx)
	        while(_alt!=2 && _alt!=antlr4.atn.ATN.INVALID_ALT_NUMBER) {
	            if(_alt===1) {
	                this.state = 204;
	                this.attribute(); 
	            }
	            this.state = 209;
	            this._errHandler.sync(this);
	            _alt = this._interp.adaptivePredict(this._input,23,this._ctx);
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



	property() {
	    let localctx = new PropertyContext(this, this._ctx, this.state);
	    this.enterRule(localctx, 34, VellumParser.RULE_property);
	    try {
	        this.state = 212;
	        this._errHandler.sync(this);
	        switch(this._input.LA(1)) {
	        case 26:
	            this.enterOuterAlt(localctx, 1);
	            this.state = 210;
	            this.attribute();
	            break;
	        case 13:
	        case 14:
	        case 15:
	        case 16:
	        case 17:
	        case 18:
	        case 19:
	        case 20:
	        case 21:
	        case 22:
	            this.enterOuterAlt(localctx, 2);
	            this.state = 211;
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
	    this.enterRule(localctx, 36, VellumParser.RULE_attribute);
	    try {
	        this.enterOuterAlt(localctx, 1);
	        this.state = 214;
	        this.match(VellumParser.ID);
	        this.state = 215;
	        this.match(VellumParser.T__11);
	        this.state = 216;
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
	    this.enterRule(localctx, 38, VellumParser.RULE_value);
	    var _la = 0;
	    try {
	        this.enterOuterAlt(localctx, 1);
	        this.state = 218;
	        _la = this._input.LA(1);
	        if(!((((_la) & ~0x1f) === 0 && ((1 << _la) & 251658240) !== 0))) {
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
	    this.enterRule(localctx, 40, VellumParser.RULE_placement);
	    var _la = 0;
	    try {
	        this.state = 228;
	        this._errHandler.sync(this);
	        switch(this._input.LA(1)) {
	        case 13:
	        case 14:
	        case 15:
	        case 16:
	            this.enterOuterAlt(localctx, 1);
	            this.state = 220;
	            this.direction();
	            this.state = 221;
	            this.match(VellumParser.ID);
	            this.state = 223;
	            this._errHandler.sync(this);
	            _la = this._input.LA(1);
	            if(_la===23) {
	                this.state = 222;
	                this.gap();
	            }

	            break;
	        case 17:
	        case 18:
	        case 19:
	        case 20:
	        case 21:
	        case 22:
	            this.enterOuterAlt(localctx, 2);
	            this.state = 225;
	            this.alignment();
	            this.state = 226;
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
	    this.enterRule(localctx, 42, VellumParser.RULE_direction);
	    var _la = 0;
	    try {
	        this.enterOuterAlt(localctx, 1);
	        this.state = 230;
	        _la = this._input.LA(1);
	        if(!((((_la) & ~0x1f) === 0 && ((1 << _la) & 122880) !== 0))) {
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
	    this.enterRule(localctx, 44, VellumParser.RULE_alignment);
	    var _la = 0;
	    try {
	        this.enterOuterAlt(localctx, 1);
	        this.state = 232;
	        _la = this._input.LA(1);
	        if(!((((_la) & ~0x1f) === 0 && ((1 << _la) & 8257536) !== 0))) {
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
	    this.enterRule(localctx, 46, VellumParser.RULE_gap);
	    try {
	        this.enterOuterAlt(localctx, 1);
	        this.state = 234;
	        this.match(VellumParser.T__22);
	        this.state = 235;
	        this.match(VellumParser.T__11);
	        this.state = 236;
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
VellumParser.T__21 = 22;
VellumParser.T__22 = 23;
VellumParser.HEX = 24;
VellumParser.NUMBER = 25;
VellumParser.ID = 26;
VellumParser.STRING = 27;
VellumParser.LINE_COMMENT = 28;
VellumParser.WS = 29;
VellumParser.SOURCE = 30;
VellumParser.SCOPE = 31;
VellumParser.PLACED = 32;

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
VellumParser.RULE_viewDecl = 10;
VellumParser.RULE_viewKind = 11;
VellumParser.RULE_viewLine = 12;
VellumParser.RULE_viewPlacement = 13;
VellumParser.RULE_blockPlacement = 14;
VellumParser.RULE_viewHide = 15;
VellumParser.RULE_viewSides = 16;
VellumParser.RULE_property = 17;
VellumParser.RULE_attribute = 18;
VellumParser.RULE_value = 19;
VellumParser.RULE_placement = 20;
VellumParser.RULE_direction = 21;
VellumParser.RULE_alignment = 22;
VellumParser.RULE_gap = 23;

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

	viewDecl() {
	    return this.getTypedRuleContext(ViewDeclContext,0);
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



class ViewDeclContext extends antlr4.ParserRuleContext {

    constructor(parser, parent, invokingState) {
        if(parent===undefined) {
            parent = null;
        }
        if(invokingState===undefined || invokingState===null) {
            invokingState = -1;
        }
        super(parent, invokingState);
        this.parser = parser;
        this.ruleIndex = VellumParser.RULE_viewDecl;
        this.keyword = null;
    }

	viewKind() {
	    return this.getTypedRuleContext(ViewKindContext,0);
	};

	SCOPE() {
	    return this.getToken(VellumParser.SCOPE, 0);
	};

	viewLine = function(i) {
	    if(i===undefined) {
	        i = null;
	    }
	    if(i===null) {
	        return this.getTypedRuleContexts(ViewLineContext);
	    } else {
	        return this.getTypedRuleContext(ViewLineContext,i);
	    }
	};

	enterRule(listener) {
	    if(listener instanceof VellumListener ) {
	        listener.enterViewDecl(this);
		}
	}

	exitRule(listener) {
	    if(listener instanceof VellumListener ) {
	        listener.exitViewDecl(this);
		}
	}


}



class ViewKindContext extends antlr4.ParserRuleContext {

    constructor(parser, parent, invokingState, line) {
        if(parent===undefined) {
            parent = null;
        }
        if(invokingState===undefined || invokingState===null) {
            invokingState = -1;
        }
        super(parent, invokingState);
        this.parser = parser;
        this.ruleIndex = VellumParser.RULE_viewKind;
        this.line = null
        this.kind = null;
        this.line = line || null;
    }

	ID() {
	    return this.getToken(VellumParser.ID, 0);
	};

	enterRule(listener) {
	    if(listener instanceof VellumListener ) {
	        listener.enterViewKind(this);
		}
	}

	exitRule(listener) {
	    if(listener instanceof VellumListener ) {
	        listener.exitViewKind(this);
		}
	}


}



class ViewLineContext extends antlr4.ParserRuleContext {

    constructor(parser, parent, invokingState) {
        if(parent===undefined) {
            parent = null;
        }
        if(invokingState===undefined || invokingState===null) {
            invokingState = -1;
        }
        super(parent, invokingState);
        this.parser = parser;
        this.ruleIndex = VellumParser.RULE_viewLine;
    }

	viewPlacement() {
	    return this.getTypedRuleContext(ViewPlacementContext,0);
	};

	viewHide() {
	    return this.getTypedRuleContext(ViewHideContext,0);
	};

	viewSides() {
	    return this.getTypedRuleContext(ViewSidesContext,0);
	};

	enterRule(listener) {
	    if(listener instanceof VellumListener ) {
	        listener.enterViewLine(this);
		}
	}

	exitRule(listener) {
	    if(listener instanceof VellumListener ) {
	        listener.exitViewLine(this);
		}
	}


}



class ViewPlacementContext extends antlr4.ParserRuleContext {

    constructor(parser, parent, invokingState) {
        if(parent===undefined) {
            parent = null;
        }
        if(invokingState===undefined || invokingState===null) {
            invokingState = -1;
        }
        super(parent, invokingState);
        this.parser = parser;
        this.ruleIndex = VellumParser.RULE_viewPlacement;
    }

	ID() {
	    return this.getToken(VellumParser.ID, 0);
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
	        listener.enterViewPlacement(this);
		}
	}

	exitRule(listener) {
	    if(listener instanceof VellumListener ) {
	        listener.exitViewPlacement(this);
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



class ViewHideContext extends antlr4.ParserRuleContext {

    constructor(parser, parent, invokingState) {
        if(parent===undefined) {
            parent = null;
        }
        if(invokingState===undefined || invokingState===null) {
            invokingState = -1;
        }
        super(parent, invokingState);
        this.parser = parser;
        this.ruleIndex = VellumParser.RULE_viewHide;
    }

	ID() {
	    return this.getToken(VellumParser.ID, 0);
	};

	enterRule(listener) {
	    if(listener instanceof VellumListener ) {
	        listener.enterViewHide(this);
		}
	}

	exitRule(listener) {
	    if(listener instanceof VellumListener ) {
	        listener.exitViewHide(this);
		}
	}


}



class ViewSidesContext extends antlr4.ParserRuleContext {

    constructor(parser, parent, invokingState) {
        if(parent===undefined) {
            parent = null;
        }
        if(invokingState===undefined || invokingState===null) {
            invokingState = -1;
        }
        super(parent, invokingState);
        this.parser = parser;
        this.ruleIndex = VellumParser.RULE_viewSides;
        this.source = null;
        this.target = null;
    }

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

	STRING() {
	    return this.getToken(VellumParser.STRING, 0);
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
	        listener.enterViewSides(this);
		}
	}

	exitRule(listener) {
	    if(listener instanceof VellumListener ) {
	        listener.exitViewSides(this);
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
VellumParser.ViewDeclContext = ViewDeclContext; 
VellumParser.ViewKindContext = ViewKindContext; 
VellumParser.ViewLineContext = ViewLineContext; 
VellumParser.ViewPlacementContext = ViewPlacementContext; 
VellumParser.BlockPlacementContext = BlockPlacementContext; 
VellumParser.ViewHideContext = ViewHideContext; 
VellumParser.ViewSidesContext = ViewSidesContext; 
VellumParser.PropertyContext = PropertyContext; 
VellumParser.AttributeContext = AttributeContext; 
VellumParser.ValueContext = ValueContext; 
VellumParser.PlacementContext = PlacementContext; 
VellumParser.DirectionContext = DirectionContext; 
VellumParser.AlignmentContext = AlignmentContext; 
VellumParser.GapContext = GapContext; 
