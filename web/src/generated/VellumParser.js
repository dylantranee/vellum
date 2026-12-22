// Generated from Vellum.g4 by ANTLR 4.13.2
// jshint ignore: start
import antlr4 from 'antlr4';
import VellumListener from './VellumListener.js';
const serializedATN = [4,1,31,226,2,0,7,0,2,1,7,1,2,2,7,2,2,3,7,3,2,4,7,
4,2,5,7,5,2,6,7,6,2,7,7,7,2,8,7,8,2,9,7,9,2,10,7,10,2,11,7,11,2,12,7,12,
2,13,7,13,2,14,7,14,2,15,7,15,2,16,7,16,2,17,7,17,2,18,7,18,2,19,7,19,2,
20,7,20,2,21,7,21,2,22,7,22,2,23,7,23,1,0,5,0,50,8,0,10,0,12,0,53,9,0,1,
0,1,0,1,1,1,1,1,1,1,1,1,1,1,1,3,1,63,8,1,1,2,1,2,1,2,5,2,68,8,2,10,2,12,
2,71,9,2,1,3,1,3,1,3,1,4,1,4,1,4,1,4,5,4,80,8,4,10,4,12,4,83,9,4,1,5,1,5,
1,5,1,5,5,5,89,8,5,10,5,12,5,92,9,5,1,5,1,5,5,5,96,8,5,10,5,12,5,99,9,5,
1,5,3,5,102,8,5,1,6,1,6,1,6,1,6,1,6,5,6,109,8,6,10,6,12,6,112,9,6,1,6,1,
6,5,6,116,8,6,10,6,12,6,119,9,6,1,6,3,6,122,8,6,1,7,1,7,1,7,1,7,1,7,5,7,
129,8,7,10,7,12,7,132,9,7,1,8,1,8,1,9,1,9,1,9,1,9,1,9,5,9,141,8,9,10,9,12,
9,144,9,9,1,10,1,10,1,10,3,10,149,8,10,1,10,1,10,5,10,153,8,10,10,10,12,
10,156,9,10,1,10,3,10,159,8,10,1,11,1,11,1,11,1,12,1,12,1,12,3,12,167,8,
12,1,13,1,13,4,13,171,8,13,11,13,12,13,172,1,14,1,14,1,14,1,15,1,15,1,15,
1,15,3,15,182,8,15,1,15,5,15,185,8,15,10,15,12,15,188,9,15,1,16,1,16,3,16,
192,8,16,1,17,1,17,1,17,1,17,1,18,1,18,1,19,1,19,1,19,3,19,203,8,19,1,19,
3,19,206,8,19,1,20,1,20,1,20,3,20,211,8,20,1,20,1,20,1,20,3,20,216,8,20,
1,21,1,21,1,22,1,22,1,23,1,23,1,23,1,23,1,23,0,0,24,0,2,4,6,8,10,12,14,16,
18,20,22,24,26,28,30,32,34,36,38,40,42,44,46,0,6,2,0,2,5,26,26,2,0,26,26,
30,30,2,0,3,5,26,26,1,0,24,27,1,0,12,15,1,0,16,21,232,0,51,1,0,0,0,2,62,
1,0,0,0,4,64,1,0,0,0,6,72,1,0,0,0,8,75,1,0,0,0,10,84,1,0,0,0,12,103,1,0,
0,0,14,123,1,0,0,0,16,133,1,0,0,0,18,135,1,0,0,0,20,145,1,0,0,0,22,160,1,
0,0,0,24,166,1,0,0,0,26,168,1,0,0,0,28,174,1,0,0,0,30,177,1,0,0,0,32,191,
1,0,0,0,34,193,1,0,0,0,36,197,1,0,0,0,38,205,1,0,0,0,40,215,1,0,0,0,42,217,
1,0,0,0,44,219,1,0,0,0,46,221,1,0,0,0,48,50,3,2,1,0,49,48,1,0,0,0,50,53,
1,0,0,0,51,49,1,0,0,0,51,52,1,0,0,0,52,54,1,0,0,0,53,51,1,0,0,0,54,55,5,
0,0,1,55,1,1,0,0,0,56,63,3,4,2,0,57,63,3,8,4,0,58,63,3,10,5,0,59,63,3,12,
6,0,60,63,3,18,9,0,61,63,3,20,10,0,62,56,1,0,0,0,62,57,1,0,0,0,62,58,1,0,
0,0,62,59,1,0,0,0,62,60,1,0,0,0,62,61,1,0,0,0,63,3,1,0,0,0,64,65,5,1,0,0,
65,69,3,6,3,0,66,68,3,34,17,0,67,66,1,0,0,0,68,71,1,0,0,0,69,67,1,0,0,0,
69,70,1,0,0,0,70,5,1,0,0,0,71,69,1,0,0,0,72,73,4,3,0,1,73,74,7,0,0,0,74,
7,1,0,0,0,75,76,5,2,0,0,76,77,5,26,0,0,77,81,5,27,0,0,78,80,3,32,16,0,79,
78,1,0,0,0,80,83,1,0,0,0,81,79,1,0,0,0,81,82,1,0,0,0,82,9,1,0,0,0,83,81,
1,0,0,0,84,85,5,3,0,0,85,86,5,26,0,0,86,90,5,27,0,0,87,89,3,32,16,0,88,87,
1,0,0,0,89,92,1,0,0,0,90,88,1,0,0,0,90,91,1,0,0,0,91,101,1,0,0,0,92,90,1,
0,0,0,93,97,5,6,0,0,94,96,3,14,7,0,95,94,1,0,0,0,96,99,1,0,0,0,97,95,1,0,
0,0,97,98,1,0,0,0,98,100,1,0,0,0,99,97,1,0,0,0,100,102,5,7,0,0,101,93,1,
0,0,0,101,102,1,0,0,0,102,11,1,0,0,0,103,104,5,4,0,0,104,105,5,26,0,0,105,
110,5,27,0,0,106,109,3,34,17,0,107,109,3,16,8,0,108,106,1,0,0,0,108,107,
1,0,0,0,109,112,1,0,0,0,110,108,1,0,0,0,110,111,1,0,0,0,111,121,1,0,0,0,
112,110,1,0,0,0,113,117,5,6,0,0,114,116,3,10,5,0,115,114,1,0,0,0,116,119,
1,0,0,0,117,115,1,0,0,0,117,118,1,0,0,0,118,120,1,0,0,0,119,117,1,0,0,0,
120,122,5,7,0,0,121,113,1,0,0,0,121,122,1,0,0,0,122,13,1,0,0,0,123,124,5,
5,0,0,124,125,5,26,0,0,125,130,5,27,0,0,126,129,3,34,17,0,127,129,3,16,8,
0,128,126,1,0,0,0,128,127,1,0,0,0,129,132,1,0,0,0,130,128,1,0,0,0,130,131,
1,0,0,0,131,15,1,0,0,0,132,130,1,0,0,0,133,134,3,38,19,0,134,17,1,0,0,0,
135,136,7,1,0,0,136,137,5,8,0,0,137,138,5,26,0,0,138,142,5,27,0,0,139,141,
3,34,17,0,140,139,1,0,0,0,141,144,1,0,0,0,142,140,1,0,0,0,142,143,1,0,0,
0,143,19,1,0,0,0,144,142,1,0,0,0,145,146,5,9,0,0,146,148,3,22,11,0,147,149,
5,31,0,0,148,147,1,0,0,0,148,149,1,0,0,0,149,158,1,0,0,0,150,154,5,6,0,0,
151,153,3,24,12,0,152,151,1,0,0,0,153,156,1,0,0,0,154,152,1,0,0,0,154,155,
1,0,0,0,155,157,1,0,0,0,156,154,1,0,0,0,157,159,5,7,0,0,158,150,1,0,0,0,
158,159,1,0,0,0,159,21,1,0,0,0,160,161,4,11,1,1,161,162,7,2,0,0,162,23,1,
0,0,0,163,167,3,26,13,0,164,167,3,28,14,0,165,167,3,30,15,0,166,163,1,0,
0,0,166,164,1,0,0,0,166,165,1,0,0,0,167,25,1,0,0,0,168,170,5,26,0,0,169,
171,3,38,19,0,170,169,1,0,0,0,171,172,1,0,0,0,172,170,1,0,0,0,172,173,1,
0,0,0,173,27,1,0,0,0,174,175,5,10,0,0,175,176,5,26,0,0,176,29,1,0,0,0,177,
178,7,1,0,0,178,179,5,8,0,0,179,181,5,26,0,0,180,182,5,27,0,0,181,180,1,
0,0,0,181,182,1,0,0,0,182,186,1,0,0,0,183,185,3,34,17,0,184,183,1,0,0,0,
185,188,1,0,0,0,186,184,1,0,0,0,186,187,1,0,0,0,187,31,1,0,0,0,188,186,1,
0,0,0,189,192,3,34,17,0,190,192,3,38,19,0,191,189,1,0,0,0,191,190,1,0,0,
0,192,33,1,0,0,0,193,194,5,26,0,0,194,195,5,11,0,0,195,196,3,36,18,0,196,
35,1,0,0,0,197,198,7,3,0,0,198,37,1,0,0,0,199,200,5,23,0,0,200,206,5,25,
0,0,201,203,5,23,0,0,202,201,1,0,0,0,202,203,1,0,0,0,203,204,1,0,0,0,204,
206,3,40,20,0,205,199,1,0,0,0,205,202,1,0,0,0,206,39,1,0,0,0,207,208,3,42,
21,0,208,210,5,26,0,0,209,211,3,46,23,0,210,209,1,0,0,0,210,211,1,0,0,0,
211,216,1,0,0,0,212,213,3,44,22,0,213,214,5,26,0,0,214,216,1,0,0,0,215,207,
1,0,0,0,215,212,1,0,0,0,216,41,1,0,0,0,217,218,7,4,0,0,218,43,1,0,0,0,219,
220,7,5,0,0,220,45,1,0,0,0,221,222,5,22,0,0,222,223,5,11,0,0,223,224,5,25,
0,0,224,47,1,0,0,0,26,51,62,69,81,90,97,101,108,110,117,121,128,130,142,
148,154,158,166,172,181,186,191,202,205,210,215];


const atn = new antlr4.atn.ATNDeserializer().deserialize(serializedATN);

const decisionsToDFA = atn.decisionToState.map( (ds, index) => new antlr4.dfa.DFA(ds, index) );

const sharedContextCache = new antlr4.atn.PredictionContextCache();

export default class VellumParser extends antlr4.Parser {

    static grammarFileName = "Vellum.g4";
    static literalNames = [ null, "'theme'", "'person'", "'container'", 
                            "'system'", "'component'", "'{'", "'}'", "'->'", 
                            "'view'", "'hide'", "'='", "'right-of'", "'left-of'", 
                            "'above'", "'below'", "'align-left'", "'align-right'", 
                            "'align-center'", "'align-top'", "'align-bottom'", 
                            "'align-middle'", "'gap'" ];
    static symbolicNames = [ null, null, null, null, null, null, null, null, 
                             null, null, null, null, null, null, null, null, 
                             null, null, null, null, null, null, null, "AXIS", 
                             "HEX", "NUMBER", "ID", "STRING", "LINE_COMMENT", 
                             "WS", "SOURCE", "SCOPE" ];
    static ruleNames = [ "diagram", "statement", "themeDecl", "themeKind", 
                         "personDecl", "containerDecl", "systemDecl", "componentDecl", 
                         "strayPlacement", "relationshipDecl", "viewDecl", 
                         "viewKind", "viewLine", "viewPlacement", "viewHide", 
                         "viewSides", "property", "attribute", "value", 
                         "placement", "relation", "direction", "alignment", 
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
	        while((((_la) & ~0x1f) === 0 && ((1 << _la) & 1140851230) !== 0)) {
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
	        this.state = 62;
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
	        case 26:
	        case 30:
	            this.enterOuterAlt(localctx, 5);
	            this.state = 60;
	            this.relationshipDecl();
	            break;
	        case 9:
	            this.enterOuterAlt(localctx, 6);
	            this.state = 61;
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
	        this.state = 64;
	        localctx.keyword = this.match(VellumParser.T__0);
	        this.state = 65;
	        this.themeKind((localctx.keyword == null ? 0 : localctx.keyword.line));
	        this.state = 69;
	        this._errHandler.sync(this);
	        var _alt = this._interp.adaptivePredict(this._input,2,this._ctx)
	        while(_alt!=2 && _alt!=antlr4.atn.ATN.INVALID_ALT_NUMBER) {
	            if(_alt===1) {
	                this.state = 66;
	                this.attribute(); 
	            }
	            this.state = 71;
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
	        this.state = 72;
	        if (!( localctx.start.line == localctx.line)) {
	            throw new antlr4.error.FailedPredicateException(this, "$start.line == $line");
	        }
	        this.state = 73;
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
	        this.state = 75;
	        this.match(VellumParser.T__1);
	        this.state = 76;
	        this.match(VellumParser.ID);
	        this.state = 77;
	        this.match(VellumParser.STRING);
	        this.state = 81;
	        this._errHandler.sync(this);
	        var _alt = this._interp.adaptivePredict(this._input,3,this._ctx)
	        while(_alt!=2 && _alt!=antlr4.atn.ATN.INVALID_ALT_NUMBER) {
	            if(_alt===1) {
	                this.state = 78;
	                this.property(); 
	            }
	            this.state = 83;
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
	        this.state = 84;
	        this.match(VellumParser.T__2);
	        this.state = 85;
	        this.match(VellumParser.ID);
	        this.state = 86;
	        this.match(VellumParser.STRING);
	        this.state = 90;
	        this._errHandler.sync(this);
	        var _alt = this._interp.adaptivePredict(this._input,4,this._ctx)
	        while(_alt!=2 && _alt!=antlr4.atn.ATN.INVALID_ALT_NUMBER) {
	            if(_alt===1) {
	                this.state = 87;
	                this.property(); 
	            }
	            this.state = 92;
	            this._errHandler.sync(this);
	            _alt = this._interp.adaptivePredict(this._input,4,this._ctx);
	        }

	        this.state = 101;
	        this._errHandler.sync(this);
	        _la = this._input.LA(1);
	        if(_la===6) {
	            this.state = 93;
	            this.match(VellumParser.T__5);
	            this.state = 97;
	            this._errHandler.sync(this);
	            _la = this._input.LA(1);
	            while(_la===5) {
	                this.state = 94;
	                this.componentDecl();
	                this.state = 99;
	                this._errHandler.sync(this);
	                _la = this._input.LA(1);
	            }
	            this.state = 100;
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
	        this.state = 103;
	        this.match(VellumParser.T__3);
	        this.state = 104;
	        this.match(VellumParser.ID);
	        this.state = 105;
	        this.match(VellumParser.STRING);
	        this.state = 110;
	        this._errHandler.sync(this);
	        var _alt = this._interp.adaptivePredict(this._input,8,this._ctx)
	        while(_alt!=2 && _alt!=antlr4.atn.ATN.INVALID_ALT_NUMBER) {
	            if(_alt===1) {
	                this.state = 108;
	                this._errHandler.sync(this);
	                switch(this._input.LA(1)) {
	                case 26:
	                    this.state = 106;
	                    this.attribute();
	                    break;
	                case 12:
	                case 13:
	                case 14:
	                case 15:
	                case 16:
	                case 17:
	                case 18:
	                case 19:
	                case 20:
	                case 21:
	                case 23:
	                    this.state = 107;
	                    this.strayPlacement();
	                    break;
	                default:
	                    throw new antlr4.error.NoViableAltException(this);
	                } 
	            }
	            this.state = 112;
	            this._errHandler.sync(this);
	            _alt = this._interp.adaptivePredict(this._input,8,this._ctx);
	        }

	        this.state = 121;
	        this._errHandler.sync(this);
	        _la = this._input.LA(1);
	        if(_la===6) {
	            this.state = 113;
	            this.match(VellumParser.T__5);
	            this.state = 117;
	            this._errHandler.sync(this);
	            _la = this._input.LA(1);
	            while(_la===3) {
	                this.state = 114;
	                this.containerDecl();
	                this.state = 119;
	                this._errHandler.sync(this);
	                _la = this._input.LA(1);
	            }
	            this.state = 120;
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



	componentDecl() {
	    let localctx = new ComponentDeclContext(this, this._ctx, this.state);
	    this.enterRule(localctx, 14, VellumParser.RULE_componentDecl);
	    var _la = 0;
	    try {
	        this.enterOuterAlt(localctx, 1);
	        this.state = 123;
	        this.match(VellumParser.T__4);
	        this.state = 124;
	        this.match(VellumParser.ID);
	        this.state = 125;
	        this.match(VellumParser.STRING);
	        this.state = 130;
	        this._errHandler.sync(this);
	        _la = this._input.LA(1);
	        while((((_la) & ~0x1f) === 0 && ((1 << _la) & 79687680) !== 0)) {
	            this.state = 128;
	            this._errHandler.sync(this);
	            switch(this._input.LA(1)) {
	            case 26:
	                this.state = 126;
	                this.attribute();
	                break;
	            case 12:
	            case 13:
	            case 14:
	            case 15:
	            case 16:
	            case 17:
	            case 18:
	            case 19:
	            case 20:
	            case 21:
	            case 23:
	                this.state = 127;
	                this.strayPlacement();
	                break;
	            default:
	                throw new antlr4.error.NoViableAltException(this);
	            }
	            this.state = 132;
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
	    this.enterRule(localctx, 16, VellumParser.RULE_strayPlacement);
	    try {
	        this.enterOuterAlt(localctx, 1);
	        this.state = 133;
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
	    this.enterRule(localctx, 18, VellumParser.RULE_relationshipDecl);
	    var _la = 0;
	    try {
	        this.enterOuterAlt(localctx, 1);
	        this.state = 135;
	        localctx.source = this._input.LT(1);
	        _la = this._input.LA(1);
	        if(!(_la===26 || _la===30)) {
	            localctx.source = this._errHandler.recoverInline(this);
	        }
	        else {
	        	this._errHandler.reportMatch(this);
	            this.consume();
	        }
	        this.state = 136;
	        this.match(VellumParser.T__7);
	        this.state = 137;
	        localctx.target = this.match(VellumParser.ID);
	        this.state = 138;
	        this.match(VellumParser.STRING);
	        this.state = 142;
	        this._errHandler.sync(this);
	        var _alt = this._interp.adaptivePredict(this._input,13,this._ctx)
	        while(_alt!=2 && _alt!=antlr4.atn.ATN.INVALID_ALT_NUMBER) {
	            if(_alt===1) {
	                this.state = 139;
	                this.attribute(); 
	            }
	            this.state = 144;
	            this._errHandler.sync(this);
	            _alt = this._interp.adaptivePredict(this._input,13,this._ctx);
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
	        this.state = 145;
	        localctx.keyword = this.match(VellumParser.T__8);
	        this.state = 146;
	        this.viewKind((localctx.keyword == null ? 0 : localctx.keyword.line));
	        this.state = 148;
	        this._errHandler.sync(this);
	        _la = this._input.LA(1);
	        if(_la===31) {
	            this.state = 147;
	            this.match(VellumParser.SCOPE);
	        }

	        this.state = 158;
	        this._errHandler.sync(this);
	        _la = this._input.LA(1);
	        if(_la===6) {
	            this.state = 150;
	            this.match(VellumParser.T__5);
	            this.state = 154;
	            this._errHandler.sync(this);
	            _la = this._input.LA(1);
	            while((((_la) & ~0x1f) === 0 && ((1 << _la) & 1140851712) !== 0)) {
	                this.state = 151;
	                this.viewLine();
	                this.state = 156;
	                this._errHandler.sync(this);
	                _la = this._input.LA(1);
	            }
	            this.state = 157;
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
	        this.state = 160;
	        if (!( localctx.start.line == localctx.line)) {
	            throw new antlr4.error.FailedPredicateException(this, "$start.line == $line");
	        }
	        this.state = 161;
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
	        this.state = 166;
	        this._errHandler.sync(this);
	        var la_ = this._interp.adaptivePredict(this._input,17,this._ctx);
	        switch(la_) {
	        case 1:
	            this.enterOuterAlt(localctx, 1);
	            this.state = 163;
	            this.viewPlacement();
	            break;

	        case 2:
	            this.enterOuterAlt(localctx, 2);
	            this.state = 164;
	            this.viewHide();
	            break;

	        case 3:
	            this.enterOuterAlt(localctx, 3);
	            this.state = 165;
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
	        this.state = 168;
	        this.match(VellumParser.ID);
	        this.state = 170; 
	        this._errHandler.sync(this);
	        _la = this._input.LA(1);
	        do {
	            this.state = 169;
	            this.placement();
	            this.state = 172; 
	            this._errHandler.sync(this);
	            _la = this._input.LA(1);
	        } while((((_la) & ~0x1f) === 0 && ((1 << _la) & 12578816) !== 0));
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
	    this.enterRule(localctx, 28, VellumParser.RULE_viewHide);
	    try {
	        this.enterOuterAlt(localctx, 1);
	        this.state = 174;
	        this.match(VellumParser.T__9);
	        this.state = 175;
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
	    this.enterRule(localctx, 30, VellumParser.RULE_viewSides);
	    var _la = 0;
	    try {
	        this.enterOuterAlt(localctx, 1);
	        this.state = 177;
	        localctx.source = this._input.LT(1);
	        _la = this._input.LA(1);
	        if(!(_la===26 || _la===30)) {
	            localctx.source = this._errHandler.recoverInline(this);
	        }
	        else {
	        	this._errHandler.reportMatch(this);
	            this.consume();
	        }
	        this.state = 178;
	        this.match(VellumParser.T__7);
	        this.state = 179;
	        localctx.target = this.match(VellumParser.ID);
	        this.state = 181;
	        this._errHandler.sync(this);
	        _la = this._input.LA(1);
	        if(_la===27) {
	            this.state = 180;
	            this.match(VellumParser.STRING);
	        }

	        this.state = 186;
	        this._errHandler.sync(this);
	        var _alt = this._interp.adaptivePredict(this._input,20,this._ctx)
	        while(_alt!=2 && _alt!=antlr4.atn.ATN.INVALID_ALT_NUMBER) {
	            if(_alt===1) {
	                this.state = 183;
	                this.attribute(); 
	            }
	            this.state = 188;
	            this._errHandler.sync(this);
	            _alt = this._interp.adaptivePredict(this._input,20,this._ctx);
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
	    this.enterRule(localctx, 32, VellumParser.RULE_property);
	    try {
	        this.state = 191;
	        this._errHandler.sync(this);
	        switch(this._input.LA(1)) {
	        case 26:
	            this.enterOuterAlt(localctx, 1);
	            this.state = 189;
	            this.attribute();
	            break;
	        case 12:
	        case 13:
	        case 14:
	        case 15:
	        case 16:
	        case 17:
	        case 18:
	        case 19:
	        case 20:
	        case 21:
	        case 23:
	            this.enterOuterAlt(localctx, 2);
	            this.state = 190;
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
	    this.enterRule(localctx, 34, VellumParser.RULE_attribute);
	    try {
	        this.enterOuterAlt(localctx, 1);
	        this.state = 193;
	        this.match(VellumParser.ID);
	        this.state = 194;
	        this.match(VellumParser.T__10);
	        this.state = 195;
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
	    this.enterRule(localctx, 36, VellumParser.RULE_value);
	    var _la = 0;
	    try {
	        this.enterOuterAlt(localctx, 1);
	        this.state = 197;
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
	    this.enterRule(localctx, 38, VellumParser.RULE_placement);
	    var _la = 0;
	    try {
	        this.state = 205;
	        this._errHandler.sync(this);
	        var la_ = this._interp.adaptivePredict(this._input,23,this._ctx);
	        switch(la_) {
	        case 1:
	            this.enterOuterAlt(localctx, 1);
	            this.state = 199;
	            this.match(VellumParser.AXIS);
	            this.state = 200;
	            this.match(VellumParser.NUMBER);
	            break;

	        case 2:
	            this.enterOuterAlt(localctx, 2);
	            this.state = 202;
	            this._errHandler.sync(this);
	            _la = this._input.LA(1);
	            if(_la===23) {
	                this.state = 201;
	                this.match(VellumParser.AXIS);
	            }

	            this.state = 204;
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
	    this.enterRule(localctx, 40, VellumParser.RULE_relation);
	    var _la = 0;
	    try {
	        this.state = 215;
	        this._errHandler.sync(this);
	        switch(this._input.LA(1)) {
	        case 12:
	        case 13:
	        case 14:
	        case 15:
	            this.enterOuterAlt(localctx, 1);
	            this.state = 207;
	            this.direction();
	            this.state = 208;
	            this.match(VellumParser.ID);
	            this.state = 210;
	            this._errHandler.sync(this);
	            _la = this._input.LA(1);
	            if(_la===22) {
	                this.state = 209;
	                this.gap();
	            }

	            break;
	        case 16:
	        case 17:
	        case 18:
	        case 19:
	        case 20:
	        case 21:
	            this.enterOuterAlt(localctx, 2);
	            this.state = 212;
	            this.alignment();
	            this.state = 213;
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
	        this.state = 217;
	        _la = this._input.LA(1);
	        if(!((((_la) & ~0x1f) === 0 && ((1 << _la) & 61440) !== 0))) {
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
	        this.state = 219;
	        _la = this._input.LA(1);
	        if(!((((_la) & ~0x1f) === 0 && ((1 << _la) & 4128768) !== 0))) {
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
	        this.state = 221;
	        this.match(VellumParser.T__21);
	        this.state = 222;
	        this.match(VellumParser.T__10);
	        this.state = 223;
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
VellumParser.AXIS = 23;
VellumParser.HEX = 24;
VellumParser.NUMBER = 25;
VellumParser.ID = 26;
VellumParser.STRING = 27;
VellumParser.LINE_COMMENT = 28;
VellumParser.WS = 29;
VellumParser.SOURCE = 30;
VellumParser.SCOPE = 31;

VellumParser.RULE_diagram = 0;
VellumParser.RULE_statement = 1;
VellumParser.RULE_themeDecl = 2;
VellumParser.RULE_themeKind = 3;
VellumParser.RULE_personDecl = 4;
VellumParser.RULE_containerDecl = 5;
VellumParser.RULE_systemDecl = 6;
VellumParser.RULE_componentDecl = 7;
VellumParser.RULE_strayPlacement = 8;
VellumParser.RULE_relationshipDecl = 9;
VellumParser.RULE_viewDecl = 10;
VellumParser.RULE_viewKind = 11;
VellumParser.RULE_viewLine = 12;
VellumParser.RULE_viewPlacement = 13;
VellumParser.RULE_viewHide = 14;
VellumParser.RULE_viewSides = 15;
VellumParser.RULE_property = 16;
VellumParser.RULE_attribute = 17;
VellumParser.RULE_value = 18;
VellumParser.RULE_placement = 19;
VellumParser.RULE_relation = 20;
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
