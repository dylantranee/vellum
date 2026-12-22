// Generated from Vellum.g4 by ANTLR 4.13.2
// jshint ignore: start
import antlr4 from 'antlr4';
import VellumListener from './VellumListener.js';
const serializedATN = [4,1,32,241,2,0,7,0,2,1,7,1,2,2,7,2,2,3,7,3,2,4,7,
4,2,5,7,5,2,6,7,6,2,7,7,7,2,8,7,8,2,9,7,9,2,10,7,10,2,11,7,11,2,12,7,12,
2,13,7,13,2,14,7,14,2,15,7,15,2,16,7,16,2,17,7,17,2,18,7,18,2,19,7,19,2,
20,7,20,2,21,7,21,2,22,7,22,2,23,7,23,2,24,7,24,1,0,5,0,52,8,0,10,0,12,0,
55,9,0,1,0,1,0,1,1,1,1,1,1,1,1,1,1,1,1,1,1,3,1,66,8,1,1,2,1,2,1,2,5,2,71,
8,2,10,2,12,2,74,9,2,1,3,1,3,1,3,1,4,1,4,1,4,1,4,5,4,83,8,4,10,4,12,4,86,
9,4,1,5,1,5,1,5,1,5,5,5,92,8,5,10,5,12,5,95,9,5,1,5,1,5,5,5,99,8,5,10,5,
12,5,102,9,5,1,5,3,5,105,8,5,1,6,1,6,1,6,1,6,1,6,5,6,112,8,6,10,6,12,6,115,
9,6,1,6,1,6,5,6,119,8,6,10,6,12,6,122,9,6,1,6,3,6,125,8,6,1,7,1,7,1,7,1,
7,1,7,5,7,132,8,7,10,7,12,7,135,9,7,1,7,1,7,1,8,1,8,1,8,1,8,1,8,5,8,144,
8,8,10,8,12,8,147,9,8,1,9,1,9,1,10,1,10,1,10,1,10,1,10,5,10,156,8,10,10,
10,12,10,159,9,10,1,11,1,11,1,11,3,11,164,8,11,1,11,1,11,5,11,168,8,11,10,
11,12,11,171,9,11,1,11,3,11,174,8,11,1,12,1,12,1,12,1,13,1,13,1,13,3,13,
182,8,13,1,14,1,14,4,14,186,8,14,11,14,12,14,187,1,15,1,15,1,15,1,16,1,16,
1,16,1,16,3,16,197,8,16,1,16,5,16,200,8,16,10,16,12,16,203,9,16,1,17,1,17,
3,17,207,8,17,1,18,1,18,1,18,1,18,1,19,1,19,1,20,1,20,1,20,3,20,218,8,20,
1,20,3,20,221,8,20,1,21,1,21,1,21,3,21,226,8,21,1,21,1,21,1,21,3,21,231,
8,21,1,22,1,22,1,23,1,23,1,24,1,24,1,24,1,24,1,24,0,0,25,0,2,4,6,8,10,12,
14,16,18,20,22,24,26,28,30,32,34,36,38,40,42,44,46,48,0,6,2,0,2,5,27,27,
2,0,27,27,31,31,2,0,3,5,27,27,1,0,25,28,1,0,13,16,1,0,17,22,249,0,53,1,0,
0,0,2,65,1,0,0,0,4,67,1,0,0,0,6,75,1,0,0,0,8,78,1,0,0,0,10,87,1,0,0,0,12,
106,1,0,0,0,14,126,1,0,0,0,16,138,1,0,0,0,18,148,1,0,0,0,20,150,1,0,0,0,
22,160,1,0,0,0,24,175,1,0,0,0,26,181,1,0,0,0,28,183,1,0,0,0,30,189,1,0,0,
0,32,192,1,0,0,0,34,206,1,0,0,0,36,208,1,0,0,0,38,212,1,0,0,0,40,220,1,0,
0,0,42,230,1,0,0,0,44,232,1,0,0,0,46,234,1,0,0,0,48,236,1,0,0,0,50,52,3,
2,1,0,51,50,1,0,0,0,52,55,1,0,0,0,53,51,1,0,0,0,53,54,1,0,0,0,54,56,1,0,
0,0,55,53,1,0,0,0,56,57,5,0,0,1,57,1,1,0,0,0,58,66,3,4,2,0,59,66,3,8,4,0,
60,66,3,10,5,0,61,66,3,12,6,0,62,66,3,14,7,0,63,66,3,20,10,0,64,66,3,22,
11,0,65,58,1,0,0,0,65,59,1,0,0,0,65,60,1,0,0,0,65,61,1,0,0,0,65,62,1,0,0,
0,65,63,1,0,0,0,65,64,1,0,0,0,66,3,1,0,0,0,67,68,5,1,0,0,68,72,3,6,3,0,69,
71,3,36,18,0,70,69,1,0,0,0,71,74,1,0,0,0,72,70,1,0,0,0,72,73,1,0,0,0,73,
5,1,0,0,0,74,72,1,0,0,0,75,76,4,3,0,1,76,77,7,0,0,0,77,7,1,0,0,0,78,79,5,
2,0,0,79,80,5,27,0,0,80,84,5,28,0,0,81,83,3,34,17,0,82,81,1,0,0,0,83,86,
1,0,0,0,84,82,1,0,0,0,84,85,1,0,0,0,85,9,1,0,0,0,86,84,1,0,0,0,87,88,5,3,
0,0,88,89,5,27,0,0,89,93,5,28,0,0,90,92,3,34,17,0,91,90,1,0,0,0,92,95,1,
0,0,0,93,91,1,0,0,0,93,94,1,0,0,0,94,104,1,0,0,0,95,93,1,0,0,0,96,100,5,
6,0,0,97,99,3,16,8,0,98,97,1,0,0,0,99,102,1,0,0,0,100,98,1,0,0,0,100,101,
1,0,0,0,101,103,1,0,0,0,102,100,1,0,0,0,103,105,5,7,0,0,104,96,1,0,0,0,104,
105,1,0,0,0,105,11,1,0,0,0,106,107,5,4,0,0,107,108,5,27,0,0,108,113,5,28,
0,0,109,112,3,36,18,0,110,112,3,18,9,0,111,109,1,0,0,0,111,110,1,0,0,0,112,
115,1,0,0,0,113,111,1,0,0,0,113,114,1,0,0,0,114,124,1,0,0,0,115,113,1,0,
0,0,116,120,5,6,0,0,117,119,3,10,5,0,118,117,1,0,0,0,119,122,1,0,0,0,120,
118,1,0,0,0,120,121,1,0,0,0,121,123,1,0,0,0,122,120,1,0,0,0,123,125,5,7,
0,0,124,116,1,0,0,0,124,125,1,0,0,0,125,13,1,0,0,0,126,127,5,8,0,0,127,128,
5,28,0,0,128,133,5,6,0,0,129,132,3,8,4,0,130,132,3,12,6,0,131,129,1,0,0,
0,131,130,1,0,0,0,132,135,1,0,0,0,133,131,1,0,0,0,133,134,1,0,0,0,134,136,
1,0,0,0,135,133,1,0,0,0,136,137,5,7,0,0,137,15,1,0,0,0,138,139,5,5,0,0,139,
140,5,27,0,0,140,145,5,28,0,0,141,144,3,36,18,0,142,144,3,18,9,0,143,141,
1,0,0,0,143,142,1,0,0,0,144,147,1,0,0,0,145,143,1,0,0,0,145,146,1,0,0,0,
146,17,1,0,0,0,147,145,1,0,0,0,148,149,3,40,20,0,149,19,1,0,0,0,150,151,
7,1,0,0,151,152,5,9,0,0,152,153,5,27,0,0,153,157,5,28,0,0,154,156,3,36,18,
0,155,154,1,0,0,0,156,159,1,0,0,0,157,155,1,0,0,0,157,158,1,0,0,0,158,21,
1,0,0,0,159,157,1,0,0,0,160,161,5,10,0,0,161,163,3,24,12,0,162,164,5,32,
0,0,163,162,1,0,0,0,163,164,1,0,0,0,164,173,1,0,0,0,165,169,5,6,0,0,166,
168,3,26,13,0,167,166,1,0,0,0,168,171,1,0,0,0,169,167,1,0,0,0,169,170,1,
0,0,0,170,172,1,0,0,0,171,169,1,0,0,0,172,174,5,7,0,0,173,165,1,0,0,0,173,
174,1,0,0,0,174,23,1,0,0,0,175,176,4,12,1,1,176,177,7,2,0,0,177,25,1,0,0,
0,178,182,3,28,14,0,179,182,3,30,15,0,180,182,3,32,16,0,181,178,1,0,0,0,
181,179,1,0,0,0,181,180,1,0,0,0,182,27,1,0,0,0,183,185,5,27,0,0,184,186,
3,40,20,0,185,184,1,0,0,0,186,187,1,0,0,0,187,185,1,0,0,0,187,188,1,0,0,
0,188,29,1,0,0,0,189,190,5,11,0,0,190,191,5,27,0,0,191,31,1,0,0,0,192,193,
7,1,0,0,193,194,5,9,0,0,194,196,5,27,0,0,195,197,5,28,0,0,196,195,1,0,0,
0,196,197,1,0,0,0,197,201,1,0,0,0,198,200,3,36,18,0,199,198,1,0,0,0,200,
203,1,0,0,0,201,199,1,0,0,0,201,202,1,0,0,0,202,33,1,0,0,0,203,201,1,0,0,
0,204,207,3,36,18,0,205,207,3,40,20,0,206,204,1,0,0,0,206,205,1,0,0,0,207,
35,1,0,0,0,208,209,5,27,0,0,209,210,5,12,0,0,210,211,3,38,19,0,211,37,1,
0,0,0,212,213,7,3,0,0,213,39,1,0,0,0,214,215,5,24,0,0,215,221,5,26,0,0,216,
218,5,24,0,0,217,216,1,0,0,0,217,218,1,0,0,0,218,219,1,0,0,0,219,221,3,42,
21,0,220,214,1,0,0,0,220,217,1,0,0,0,221,41,1,0,0,0,222,223,3,44,22,0,223,
225,5,27,0,0,224,226,3,48,24,0,225,224,1,0,0,0,225,226,1,0,0,0,226,231,1,
0,0,0,227,228,3,46,23,0,228,229,5,27,0,0,229,231,1,0,0,0,230,222,1,0,0,0,
230,227,1,0,0,0,231,43,1,0,0,0,232,233,7,4,0,0,233,45,1,0,0,0,234,235,7,
5,0,0,235,47,1,0,0,0,236,237,5,23,0,0,237,238,5,12,0,0,238,239,5,26,0,0,
239,49,1,0,0,0,28,53,65,72,84,93,100,104,111,113,120,124,131,133,143,145,
157,163,169,173,181,187,196,201,206,217,220,225,230];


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
                             "AXIS", "HEX", "NUMBER", "ID", "STRING", "LINE_COMMENT", 
                             "WS", "SOURCE", "SCOPE" ];
    static ruleNames = [ "diagram", "statement", "themeDecl", "themeKind", 
                         "personDecl", "containerDecl", "systemDecl", "groupDecl", 
                         "componentDecl", "strayPlacement", "relationshipDecl", 
                         "viewDecl", "viewKind", "viewLine", "viewPlacement", 
                         "viewHide", "viewSides", "property", "attribute", 
                         "value", "placement", "relation", "direction", 
                         "alignment", "gap" ];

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
    	case 12:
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
	        this.state = 53;
	        this._errHandler.sync(this);
	        _la = this._input.LA(1);
	        while((((_la) & ~0x1f) === 0 && ((1 << _la) & 2281702686) !== 0)) {
	            this.state = 50;
	            this.statement();
	            this.state = 55;
	            this._errHandler.sync(this);
	            _la = this._input.LA(1);
	        }
	        this.state = 56;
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
	        this.state = 65;
	        this._errHandler.sync(this);
	        switch(this._input.LA(1)) {
	        case 1:
	            this.enterOuterAlt(localctx, 1);
	            this.state = 58;
	            this.themeDecl();
	            break;
	        case 2:
	            this.enterOuterAlt(localctx, 2);
	            this.state = 59;
	            this.personDecl();
	            break;
	        case 3:
	            this.enterOuterAlt(localctx, 3);
	            this.state = 60;
	            this.containerDecl();
	            break;
	        case 4:
	            this.enterOuterAlt(localctx, 4);
	            this.state = 61;
	            this.systemDecl();
	            break;
	        case 8:
	            this.enterOuterAlt(localctx, 5);
	            this.state = 62;
	            this.groupDecl();
	            break;
	        case 27:
	        case 31:
	            this.enterOuterAlt(localctx, 6);
	            this.state = 63;
	            this.relationshipDecl();
	            break;
	        case 10:
	            this.enterOuterAlt(localctx, 7);
	            this.state = 64;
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
	        this.state = 67;
	        localctx.keyword = this.match(VellumParser.T__0);
	        this.state = 68;
	        this.themeKind((localctx.keyword == null ? 0 : localctx.keyword.line));
	        this.state = 72;
	        this._errHandler.sync(this);
	        var _alt = this._interp.adaptivePredict(this._input,2,this._ctx)
	        while(_alt!=2 && _alt!=antlr4.atn.ATN.INVALID_ALT_NUMBER) {
	            if(_alt===1) {
	                this.state = 69;
	                this.attribute(); 
	            }
	            this.state = 74;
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
	        this.state = 75;
	        if (!( localctx.start.line == localctx.line)) {
	            throw new antlr4.error.FailedPredicateException(this, "$start.line == $line");
	        }
	        this.state = 76;
	        localctx.kind = this._input.LT(1);
	        _la = this._input.LA(1);
	        if(!((((_la) & ~0x1f) === 0 && ((1 << _la) & 134217788) !== 0))) {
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
	        this.state = 78;
	        this.match(VellumParser.T__1);
	        this.state = 79;
	        this.match(VellumParser.ID);
	        this.state = 80;
	        this.match(VellumParser.STRING);
	        this.state = 84;
	        this._errHandler.sync(this);
	        var _alt = this._interp.adaptivePredict(this._input,3,this._ctx)
	        while(_alt!=2 && _alt!=antlr4.atn.ATN.INVALID_ALT_NUMBER) {
	            if(_alt===1) {
	                this.state = 81;
	                this.property(); 
	            }
	            this.state = 86;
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
	        this.state = 87;
	        this.match(VellumParser.T__2);
	        this.state = 88;
	        this.match(VellumParser.ID);
	        this.state = 89;
	        this.match(VellumParser.STRING);
	        this.state = 93;
	        this._errHandler.sync(this);
	        var _alt = this._interp.adaptivePredict(this._input,4,this._ctx)
	        while(_alt!=2 && _alt!=antlr4.atn.ATN.INVALID_ALT_NUMBER) {
	            if(_alt===1) {
	                this.state = 90;
	                this.property(); 
	            }
	            this.state = 95;
	            this._errHandler.sync(this);
	            _alt = this._interp.adaptivePredict(this._input,4,this._ctx);
	        }

	        this.state = 104;
	        this._errHandler.sync(this);
	        _la = this._input.LA(1);
	        if(_la===6) {
	            this.state = 96;
	            this.match(VellumParser.T__5);
	            this.state = 100;
	            this._errHandler.sync(this);
	            _la = this._input.LA(1);
	            while(_la===5) {
	                this.state = 97;
	                this.componentDecl();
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
	        this.state = 113;
	        this._errHandler.sync(this);
	        var _alt = this._interp.adaptivePredict(this._input,8,this._ctx)
	        while(_alt!=2 && _alt!=antlr4.atn.ATN.INVALID_ALT_NUMBER) {
	            if(_alt===1) {
	                this.state = 111;
	                this._errHandler.sync(this);
	                switch(this._input.LA(1)) {
	                case 27:
	                    this.state = 109;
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
	                case 24:
	                    this.state = 110;
	                    this.strayPlacement();
	                    break;
	                default:
	                    throw new antlr4.error.NoViableAltException(this);
	                } 
	            }
	            this.state = 115;
	            this._errHandler.sync(this);
	            _alt = this._interp.adaptivePredict(this._input,8,this._ctx);
	        }

	        this.state = 124;
	        this._errHandler.sync(this);
	        _la = this._input.LA(1);
	        if(_la===6) {
	            this.state = 116;
	            this.match(VellumParser.T__5);
	            this.state = 120;
	            this._errHandler.sync(this);
	            _la = this._input.LA(1);
	            while(_la===3) {
	                this.state = 117;
	                this.containerDecl();
	                this.state = 122;
	                this._errHandler.sync(this);
	                _la = this._input.LA(1);
	            }
	            this.state = 123;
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
	        this.state = 126;
	        this.match(VellumParser.T__7);
	        this.state = 127;
	        this.match(VellumParser.STRING);
	        this.state = 128;
	        this.match(VellumParser.T__5);
	        this.state = 133;
	        this._errHandler.sync(this);
	        _la = this._input.LA(1);
	        while(_la===2 || _la===4) {
	            this.state = 131;
	            this._errHandler.sync(this);
	            switch(this._input.LA(1)) {
	            case 2:
	                this.state = 129;
	                this.personDecl();
	                break;
	            case 4:
	                this.state = 130;
	                this.systemDecl();
	                break;
	            default:
	                throw new antlr4.error.NoViableAltException(this);
	            }
	            this.state = 135;
	            this._errHandler.sync(this);
	            _la = this._input.LA(1);
	        }
	        this.state = 136;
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
	    var _la = 0;
	    try {
	        this.enterOuterAlt(localctx, 1);
	        this.state = 138;
	        this.match(VellumParser.T__4);
	        this.state = 139;
	        this.match(VellumParser.ID);
	        this.state = 140;
	        this.match(VellumParser.STRING);
	        this.state = 145;
	        this._errHandler.sync(this);
	        _la = this._input.LA(1);
	        while((((_la) & ~0x1f) === 0 && ((1 << _la) & 159375360) !== 0)) {
	            this.state = 143;
	            this._errHandler.sync(this);
	            switch(this._input.LA(1)) {
	            case 27:
	                this.state = 141;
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
	            case 24:
	                this.state = 142;
	                this.strayPlacement();
	                break;
	            default:
	                throw new antlr4.error.NoViableAltException(this);
	            }
	            this.state = 147;
	            this._errHandler.sync(this);
	            _la = this._input.LA(1);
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



	strayPlacement() {
	    let localctx = new StrayPlacementContext(this, this._ctx, this.state);
	    this.enterRule(localctx, 18, VellumParser.RULE_strayPlacement);
	    try {
	        this.enterOuterAlt(localctx, 1);
	        this.state = 148;
	        this.placement();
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
	    this.enterRule(localctx, 20, VellumParser.RULE_relationshipDecl);
	    var _la = 0;
	    try {
	        this.enterOuterAlt(localctx, 1);
	        this.state = 150;
	        localctx.source = this._input.LT(1);
	        _la = this._input.LA(1);
	        if(!(_la===27 || _la===31)) {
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
	    this.enterRule(localctx, 22, VellumParser.RULE_viewDecl);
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
	        if(_la===32) {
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
	            while((((_la) & ~0x1f) === 0 && ((1 << _la) & 2281703424) !== 0)) {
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
	    this.enterRule(localctx, 24, VellumParser.RULE_viewKind);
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
	        if(!((((_la) & ~0x1f) === 0 && ((1 << _la) & 134217784) !== 0))) {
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
	    this.enterRule(localctx, 26, VellumParser.RULE_viewLine);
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
	    this.enterRule(localctx, 28, VellumParser.RULE_viewPlacement);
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
	        } while((((_la) & ~0x1f) === 0 && ((1 << _la) & 25157632) !== 0));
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
	        this.state = 189;
	        this.match(VellumParser.T__10);
	        this.state = 190;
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
	        this.state = 192;
	        localctx.source = this._input.LT(1);
	        _la = this._input.LA(1);
	        if(!(_la===27 || _la===31)) {
	            localctx.source = this._errHandler.recoverInline(this);
	        }
	        else {
	        	this._errHandler.reportMatch(this);
	            this.consume();
	        }
	        this.state = 193;
	        this.match(VellumParser.T__8);
	        this.state = 194;
	        localctx.target = this.match(VellumParser.ID);
	        this.state = 196;
	        this._errHandler.sync(this);
	        _la = this._input.LA(1);
	        if(_la===28) {
	            this.state = 195;
	            this.match(VellumParser.STRING);
	        }

	        this.state = 201;
	        this._errHandler.sync(this);
	        var _alt = this._interp.adaptivePredict(this._input,22,this._ctx)
	        while(_alt!=2 && _alt!=antlr4.atn.ATN.INVALID_ALT_NUMBER) {
	            if(_alt===1) {
	                this.state = 198;
	                this.attribute(); 
	            }
	            this.state = 203;
	            this._errHandler.sync(this);
	            _alt = this._interp.adaptivePredict(this._input,22,this._ctx);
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
	        this.state = 206;
	        this._errHandler.sync(this);
	        switch(this._input.LA(1)) {
	        case 27:
	            this.enterOuterAlt(localctx, 1);
	            this.state = 204;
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
	        case 24:
	            this.enterOuterAlt(localctx, 2);
	            this.state = 205;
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
	        this.state = 208;
	        this.match(VellumParser.ID);
	        this.state = 209;
	        this.match(VellumParser.T__11);
	        this.state = 210;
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
	        this.state = 212;
	        _la = this._input.LA(1);
	        if(!((((_la) & ~0x1f) === 0 && ((1 << _la) & 503316480) !== 0))) {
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
	        this.state = 220;
	        this._errHandler.sync(this);
	        var la_ = this._interp.adaptivePredict(this._input,25,this._ctx);
	        switch(la_) {
	        case 1:
	            this.enterOuterAlt(localctx, 1);
	            this.state = 214;
	            this.match(VellumParser.AXIS);
	            this.state = 215;
	            this.match(VellumParser.NUMBER);
	            break;

	        case 2:
	            this.enterOuterAlt(localctx, 2);
	            this.state = 217;
	            this._errHandler.sync(this);
	            _la = this._input.LA(1);
	            if(_la===24) {
	                this.state = 216;
	                this.match(VellumParser.AXIS);
	            }

	            this.state = 219;
	            this.relation();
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



	relation() {
	    let localctx = new RelationContext(this, this._ctx, this.state);
	    this.enterRule(localctx, 42, VellumParser.RULE_relation);
	    var _la = 0;
	    try {
	        this.state = 230;
	        this._errHandler.sync(this);
	        switch(this._input.LA(1)) {
	        case 13:
	        case 14:
	        case 15:
	        case 16:
	            this.enterOuterAlt(localctx, 1);
	            this.state = 222;
	            this.direction();
	            this.state = 223;
	            this.match(VellumParser.ID);
	            this.state = 225;
	            this._errHandler.sync(this);
	            _la = this._input.LA(1);
	            if(_la===23) {
	                this.state = 224;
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
	            this.state = 227;
	            this.alignment();
	            this.state = 228;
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
	    this.enterRule(localctx, 44, VellumParser.RULE_direction);
	    var _la = 0;
	    try {
	        this.enterOuterAlt(localctx, 1);
	        this.state = 232;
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
	    this.enterRule(localctx, 46, VellumParser.RULE_alignment);
	    var _la = 0;
	    try {
	        this.enterOuterAlt(localctx, 1);
	        this.state = 234;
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
	    this.enterRule(localctx, 48, VellumParser.RULE_gap);
	    try {
	        this.enterOuterAlt(localctx, 1);
	        this.state = 236;
	        this.match(VellumParser.T__22);
	        this.state = 237;
	        this.match(VellumParser.T__11);
	        this.state = 238;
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
VellumParser.AXIS = 24;
VellumParser.HEX = 25;
VellumParser.NUMBER = 26;
VellumParser.ID = 27;
VellumParser.STRING = 28;
VellumParser.LINE_COMMENT = 29;
VellumParser.WS = 30;
VellumParser.SOURCE = 31;
VellumParser.SCOPE = 32;

VellumParser.RULE_diagram = 0;
VellumParser.RULE_statement = 1;
VellumParser.RULE_themeDecl = 2;
VellumParser.RULE_themeKind = 3;
VellumParser.RULE_personDecl = 4;
VellumParser.RULE_containerDecl = 5;
VellumParser.RULE_systemDecl = 6;
VellumParser.RULE_groupDecl = 7;
VellumParser.RULE_componentDecl = 8;
VellumParser.RULE_strayPlacement = 9;
VellumParser.RULE_relationshipDecl = 10;
VellumParser.RULE_viewDecl = 11;
VellumParser.RULE_viewKind = 12;
VellumParser.RULE_viewLine = 13;
VellumParser.RULE_viewPlacement = 14;
VellumParser.RULE_viewHide = 15;
VellumParser.RULE_viewSides = 16;
VellumParser.RULE_property = 17;
VellumParser.RULE_attribute = 18;
VellumParser.RULE_value = 19;
VellumParser.RULE_placement = 20;
VellumParser.RULE_relation = 21;
VellumParser.RULE_direction = 22;
VellumParser.RULE_alignment = 23;
VellumParser.RULE_gap = 24;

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

	strayPlacement = function(i) {
	    if(i===undefined) {
	        i = null;
	    }
	    if(i===null) {
	        return this.getTypedRuleContexts(StrayPlacementContext);
	    } else {
	        return this.getTypedRuleContext(StrayPlacementContext,i);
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

	strayPlacement = function(i) {
	    if(i===undefined) {
	        i = null;
	    }
	    if(i===null) {
	        return this.getTypedRuleContexts(StrayPlacementContext);
	    } else {
	        return this.getTypedRuleContext(StrayPlacementContext,i);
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



class StrayPlacementContext extends antlr4.ParserRuleContext {

    constructor(parser, parent, invokingState) {
        if(parent===undefined) {
            parent = null;
        }
        if(invokingState===undefined || invokingState===null) {
            invokingState = -1;
        }
        super(parent, invokingState);
        this.parser = parser;
        this.ruleIndex = VellumParser.RULE_strayPlacement;
    }

	placement() {
	    return this.getTypedRuleContext(PlacementContext,0);
	};

	enterRule(listener) {
	    if(listener instanceof VellumListener ) {
	        listener.enterStrayPlacement(this);
		}
	}

	exitRule(listener) {
	    if(listener instanceof VellumListener ) {
	        listener.exitStrayPlacement(this);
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

	AXIS() {
	    return this.getToken(VellumParser.AXIS, 0);
	};

	NUMBER() {
	    return this.getToken(VellumParser.NUMBER, 0);
	};

	relation() {
	    return this.getTypedRuleContext(RelationContext,0);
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



class RelationContext extends antlr4.ParserRuleContext {

    constructor(parser, parent, invokingState) {
        if(parent===undefined) {
            parent = null;
        }
        if(invokingState===undefined || invokingState===null) {
            invokingState = -1;
        }
        super(parent, invokingState);
        this.parser = parser;
        this.ruleIndex = VellumParser.RULE_relation;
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
	        listener.enterRelation(this);
		}
	}

	exitRule(listener) {
	    if(listener instanceof VellumListener ) {
	        listener.exitRelation(this);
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
VellumParser.StrayPlacementContext = StrayPlacementContext; 
VellumParser.RelationshipDeclContext = RelationshipDeclContext; 
VellumParser.ViewDeclContext = ViewDeclContext; 
VellumParser.ViewKindContext = ViewKindContext; 
VellumParser.ViewLineContext = ViewLineContext; 
VellumParser.ViewPlacementContext = ViewPlacementContext; 
VellumParser.ViewHideContext = ViewHideContext; 
VellumParser.ViewSidesContext = ViewSidesContext; 
VellumParser.PropertyContext = PropertyContext; 
VellumParser.AttributeContext = AttributeContext; 
VellumParser.ValueContext = ValueContext; 
VellumParser.PlacementContext = PlacementContext; 
VellumParser.RelationContext = RelationContext; 
VellumParser.DirectionContext = DirectionContext; 
VellumParser.AlignmentContext = AlignmentContext; 
VellumParser.GapContext = GapContext; 
