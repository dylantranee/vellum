// Generated from Vellum.g4 by ANTLR 4.13.2
// jshint ignore: start
import antlr4 from 'antlr4';
import VellumListener from './VellumListener.js';
const serializedATN = [4,1,27,142,2,0,7,0,2,1,7,1,2,2,7,2,2,3,7,3,2,4,7,
4,2,5,7,5,2,6,7,6,2,7,7,7,2,8,7,8,2,9,7,9,2,10,7,10,2,11,7,11,2,12,7,12,
2,13,7,13,2,14,7,14,2,15,7,15,1,0,5,0,34,8,0,10,0,12,0,37,9,0,1,0,1,0,1,
1,1,1,1,1,1,1,1,1,3,1,46,8,1,1,2,1,2,1,2,5,2,51,8,2,10,2,12,2,54,9,2,1,3,
1,3,1,3,1,4,1,4,1,4,1,4,5,4,63,8,4,10,4,12,4,66,9,4,1,5,1,5,1,5,1,5,5,5,
72,8,5,10,5,12,5,75,9,5,1,6,1,6,1,6,1,6,5,6,81,8,6,10,6,12,6,84,9,6,1,6,
1,6,5,6,88,8,6,10,6,12,6,91,9,6,1,6,3,6,94,8,6,1,7,1,7,1,7,1,7,1,7,5,7,101,
8,7,10,7,12,7,104,9,7,1,8,1,8,3,8,108,8,8,1,9,1,9,1,9,1,9,1,10,1,10,1,11,
1,11,1,11,3,11,119,8,11,1,11,3,11,122,8,11,1,12,1,12,1,12,3,12,127,8,12,
1,12,1,12,1,12,3,12,132,8,12,1,13,1,13,1,14,1,14,1,15,1,15,1,15,1,15,1,15,
0,0,16,0,2,4,6,8,10,12,14,16,18,20,22,24,26,28,30,0,5,2,0,2,4,23,23,2,0,
23,23,27,27,1,0,21,24,1,0,9,12,1,0,13,18,142,0,35,1,0,0,0,2,45,1,0,0,0,4,
47,1,0,0,0,6,55,1,0,0,0,8,58,1,0,0,0,10,67,1,0,0,0,12,76,1,0,0,0,14,95,1,
0,0,0,16,107,1,0,0,0,18,109,1,0,0,0,20,113,1,0,0,0,22,121,1,0,0,0,24,131,
1,0,0,0,26,133,1,0,0,0,28,135,1,0,0,0,30,137,1,0,0,0,32,34,3,2,1,0,33,32,
1,0,0,0,34,37,1,0,0,0,35,33,1,0,0,0,35,36,1,0,0,0,36,38,1,0,0,0,37,35,1,
0,0,0,38,39,5,0,0,1,39,1,1,0,0,0,40,46,3,4,2,0,41,46,3,8,4,0,42,46,3,10,
5,0,43,46,3,12,6,0,44,46,3,14,7,0,45,40,1,0,0,0,45,41,1,0,0,0,45,42,1,0,
0,0,45,43,1,0,0,0,45,44,1,0,0,0,46,3,1,0,0,0,47,48,5,1,0,0,48,52,3,6,3,0,
49,51,3,18,9,0,50,49,1,0,0,0,51,54,1,0,0,0,52,50,1,0,0,0,52,53,1,0,0,0,53,
5,1,0,0,0,54,52,1,0,0,0,55,56,4,3,0,1,56,57,7,0,0,0,57,7,1,0,0,0,58,59,5,
2,0,0,59,60,5,23,0,0,60,64,5,24,0,0,61,63,3,16,8,0,62,61,1,0,0,0,63,66,1,
0,0,0,64,62,1,0,0,0,64,65,1,0,0,0,65,9,1,0,0,0,66,64,1,0,0,0,67,68,5,3,0,
0,68,69,5,23,0,0,69,73,5,24,0,0,70,72,3,16,8,0,71,70,1,0,0,0,72,75,1,0,0,
0,73,71,1,0,0,0,73,74,1,0,0,0,74,11,1,0,0,0,75,73,1,0,0,0,76,77,5,4,0,0,
77,78,5,23,0,0,78,82,5,24,0,0,79,81,3,18,9,0,80,79,1,0,0,0,81,84,1,0,0,0,
82,80,1,0,0,0,82,83,1,0,0,0,83,93,1,0,0,0,84,82,1,0,0,0,85,89,5,5,0,0,86,
88,3,10,5,0,87,86,1,0,0,0,88,91,1,0,0,0,89,87,1,0,0,0,89,90,1,0,0,0,90,92,
1,0,0,0,91,89,1,0,0,0,92,94,5,6,0,0,93,85,1,0,0,0,93,94,1,0,0,0,94,13,1,
0,0,0,95,96,7,1,0,0,96,97,5,7,0,0,97,98,5,23,0,0,98,102,5,24,0,0,99,101,
3,18,9,0,100,99,1,0,0,0,101,104,1,0,0,0,102,100,1,0,0,0,102,103,1,0,0,0,
103,15,1,0,0,0,104,102,1,0,0,0,105,108,3,18,9,0,106,108,3,22,11,0,107,105,
1,0,0,0,107,106,1,0,0,0,108,17,1,0,0,0,109,110,5,23,0,0,110,111,5,8,0,0,
111,112,3,20,10,0,112,19,1,0,0,0,113,114,7,2,0,0,114,21,1,0,0,0,115,116,
5,20,0,0,116,122,5,22,0,0,117,119,5,20,0,0,118,117,1,0,0,0,118,119,1,0,0,
0,119,120,1,0,0,0,120,122,3,24,12,0,121,115,1,0,0,0,121,118,1,0,0,0,122,
23,1,0,0,0,123,124,3,26,13,0,124,126,5,23,0,0,125,127,3,30,15,0,126,125,
1,0,0,0,126,127,1,0,0,0,127,132,1,0,0,0,128,129,3,28,14,0,129,130,5,23,0,
0,130,132,1,0,0,0,131,123,1,0,0,0,131,128,1,0,0,0,132,25,1,0,0,0,133,134,
7,3,0,0,134,27,1,0,0,0,135,136,7,4,0,0,136,29,1,0,0,0,137,138,5,19,0,0,138,
139,5,8,0,0,139,140,5,22,0,0,140,31,1,0,0,0,14,35,45,52,64,73,82,89,93,102,
107,118,121,126,131];


const atn = new antlr4.atn.ATNDeserializer().deserialize(serializedATN);

const decisionsToDFA = atn.decisionToState.map( (ds, index) => new antlr4.dfa.DFA(ds, index) );

const sharedContextCache = new antlr4.atn.PredictionContextCache();

export default class VellumParser extends antlr4.Parser {

    static grammarFileName = "Vellum.g4";
    static literalNames = [ null, "'theme'", "'person'", "'container'", 
                            "'system'", "'{'", "'}'", "'->'", "'='", "'right-of'", 
                            "'left-of'", "'above'", "'below'", "'align-left'", 
                            "'align-right'", "'align-center'", "'align-top'", 
                            "'align-bottom'", "'align-middle'", "'gap'" ];
    static symbolicNames = [ null, null, null, null, null, null, null, null, 
                             null, null, null, null, null, null, null, null, 
                             null, null, null, null, "AXIS", "HEX", "NUMBER", 
                             "ID", "STRING", "LINE_COMMENT", "WS", "SOURCE" ];
    static ruleNames = [ "diagram", "statement", "themeDecl", "themeKind", 
                         "personDecl", "containerDecl", "systemDecl", "relationshipDecl", 
                         "property", "attribute", "value", "placement", 
                         "relation", "direction", "alignment", "gap" ];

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
	        this.state = 35;
	        this._errHandler.sync(this);
	        _la = this._input.LA(1);
	        while((((_la) & ~0x1f) === 0 && ((1 << _la) & 142606366) !== 0)) {
	            this.state = 32;
	            this.statement();
	            this.state = 37;
	            this._errHandler.sync(this);
	            _la = this._input.LA(1);
	        }
	        this.state = 38;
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
	        this.state = 45;
	        this._errHandler.sync(this);
	        switch(this._input.LA(1)) {
	        case 1:
	            this.enterOuterAlt(localctx, 1);
	            this.state = 40;
	            this.themeDecl();
	            break;
	        case 2:
	            this.enterOuterAlt(localctx, 2);
	            this.state = 41;
	            this.personDecl();
	            break;
	        case 3:
	            this.enterOuterAlt(localctx, 3);
	            this.state = 42;
	            this.containerDecl();
	            break;
	        case 4:
	            this.enterOuterAlt(localctx, 4);
	            this.state = 43;
	            this.systemDecl();
	            break;
	        case 23:
	        case 27:
	            this.enterOuterAlt(localctx, 5);
	            this.state = 44;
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
	        this.state = 47;
	        localctx.keyword = this.match(VellumParser.T__0);
	        this.state = 48;
	        this.themeKind((localctx.keyword == null ? 0 : localctx.keyword.line));
	        this.state = 52;
	        this._errHandler.sync(this);
	        var _alt = this._interp.adaptivePredict(this._input,2,this._ctx)
	        while(_alt!=2 && _alt!=antlr4.atn.ATN.INVALID_ALT_NUMBER) {
	            if(_alt===1) {
	                this.state = 49;
	                this.attribute(); 
	            }
	            this.state = 54;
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
	        this.state = 55;
	        if (!( localctx.start.line == localctx.line)) {
	            throw new antlr4.error.FailedPredicateException(this, "$start.line == $line");
	        }
	        this.state = 56;
	        localctx.kind = this._input.LT(1);
	        _la = this._input.LA(1);
	        if(!((((_la) & ~0x1f) === 0 && ((1 << _la) & 8388636) !== 0))) {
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
	        this.state = 58;
	        this.match(VellumParser.T__1);
	        this.state = 59;
	        this.match(VellumParser.ID);
	        this.state = 60;
	        this.match(VellumParser.STRING);
	        this.state = 64;
	        this._errHandler.sync(this);
	        var _alt = this._interp.adaptivePredict(this._input,3,this._ctx)
	        while(_alt!=2 && _alt!=antlr4.atn.ATN.INVALID_ALT_NUMBER) {
	            if(_alt===1) {
	                this.state = 61;
	                this.property(); 
	            }
	            this.state = 66;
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
	    try {
	        this.enterOuterAlt(localctx, 1);
	        this.state = 67;
	        this.match(VellumParser.T__2);
	        this.state = 68;
	        this.match(VellumParser.ID);
	        this.state = 69;
	        this.match(VellumParser.STRING);
	        this.state = 73;
	        this._errHandler.sync(this);
	        var _alt = this._interp.adaptivePredict(this._input,4,this._ctx)
	        while(_alt!=2 && _alt!=antlr4.atn.ATN.INVALID_ALT_NUMBER) {
	            if(_alt===1) {
	                this.state = 70;
	                this.property(); 
	            }
	            this.state = 75;
	            this._errHandler.sync(this);
	            _alt = this._interp.adaptivePredict(this._input,4,this._ctx);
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
	        this.state = 76;
	        this.match(VellumParser.T__3);
	        this.state = 77;
	        this.match(VellumParser.ID);
	        this.state = 78;
	        this.match(VellumParser.STRING);
	        this.state = 82;
	        this._errHandler.sync(this);
	        var _alt = this._interp.adaptivePredict(this._input,5,this._ctx)
	        while(_alt!=2 && _alt!=antlr4.atn.ATN.INVALID_ALT_NUMBER) {
	            if(_alt===1) {
	                this.state = 79;
	                this.attribute(); 
	            }
	            this.state = 84;
	            this._errHandler.sync(this);
	            _alt = this._interp.adaptivePredict(this._input,5,this._ctx);
	        }

	        this.state = 93;
	        this._errHandler.sync(this);
	        _la = this._input.LA(1);
	        if(_la===5) {
	            this.state = 85;
	            this.match(VellumParser.T__4);
	            this.state = 89;
	            this._errHandler.sync(this);
	            _la = this._input.LA(1);
	            while(_la===3) {
	                this.state = 86;
	                this.containerDecl();
	                this.state = 91;
	                this._errHandler.sync(this);
	                _la = this._input.LA(1);
	            }
	            this.state = 92;
	            this.match(VellumParser.T__5);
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
	    this.enterRule(localctx, 14, VellumParser.RULE_relationshipDecl);
	    var _la = 0;
	    try {
	        this.enterOuterAlt(localctx, 1);
	        this.state = 95;
	        localctx.source = this._input.LT(1);
	        _la = this._input.LA(1);
	        if(!(_la===23 || _la===27)) {
	            localctx.source = this._errHandler.recoverInline(this);
	        }
	        else {
	        	this._errHandler.reportMatch(this);
	            this.consume();
	        }
	        this.state = 96;
	        this.match(VellumParser.T__6);
	        this.state = 97;
	        localctx.target = this.match(VellumParser.ID);
	        this.state = 98;
	        this.match(VellumParser.STRING);
	        this.state = 102;
	        this._errHandler.sync(this);
	        var _alt = this._interp.adaptivePredict(this._input,8,this._ctx)
	        while(_alt!=2 && _alt!=antlr4.atn.ATN.INVALID_ALT_NUMBER) {
	            if(_alt===1) {
	                this.state = 99;
	                this.attribute(); 
	            }
	            this.state = 104;
	            this._errHandler.sync(this);
	            _alt = this._interp.adaptivePredict(this._input,8,this._ctx);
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
	    this.enterRule(localctx, 16, VellumParser.RULE_property);
	    try {
	        this.state = 107;
	        this._errHandler.sync(this);
	        switch(this._input.LA(1)) {
	        case 23:
	            this.enterOuterAlt(localctx, 1);
	            this.state = 105;
	            this.attribute();
	            break;
	        case 9:
	        case 10:
	        case 11:
	        case 12:
	        case 13:
	        case 14:
	        case 15:
	        case 16:
	        case 17:
	        case 18:
	        case 20:
	            this.enterOuterAlt(localctx, 2);
	            this.state = 106;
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
	    this.enterRule(localctx, 18, VellumParser.RULE_attribute);
	    try {
	        this.enterOuterAlt(localctx, 1);
	        this.state = 109;
	        this.match(VellumParser.ID);
	        this.state = 110;
	        this.match(VellumParser.T__7);
	        this.state = 111;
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
	    this.enterRule(localctx, 20, VellumParser.RULE_value);
	    var _la = 0;
	    try {
	        this.enterOuterAlt(localctx, 1);
	        this.state = 113;
	        _la = this._input.LA(1);
	        if(!((((_la) & ~0x1f) === 0 && ((1 << _la) & 31457280) !== 0))) {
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
	    this.enterRule(localctx, 22, VellumParser.RULE_placement);
	    var _la = 0;
	    try {
	        this.state = 121;
	        this._errHandler.sync(this);
	        var la_ = this._interp.adaptivePredict(this._input,11,this._ctx);
	        switch(la_) {
	        case 1:
	            this.enterOuterAlt(localctx, 1);
	            this.state = 115;
	            this.match(VellumParser.AXIS);
	            this.state = 116;
	            this.match(VellumParser.NUMBER);
	            break;

	        case 2:
	            this.enterOuterAlt(localctx, 2);
	            this.state = 118;
	            this._errHandler.sync(this);
	            _la = this._input.LA(1);
	            if(_la===20) {
	                this.state = 117;
	                this.match(VellumParser.AXIS);
	            }

	            this.state = 120;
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
	    this.enterRule(localctx, 24, VellumParser.RULE_relation);
	    var _la = 0;
	    try {
	        this.state = 131;
	        this._errHandler.sync(this);
	        switch(this._input.LA(1)) {
	        case 9:
	        case 10:
	        case 11:
	        case 12:
	            this.enterOuterAlt(localctx, 1);
	            this.state = 123;
	            this.direction();
	            this.state = 124;
	            this.match(VellumParser.ID);
	            this.state = 126;
	            this._errHandler.sync(this);
	            _la = this._input.LA(1);
	            if(_la===19) {
	                this.state = 125;
	                this.gap();
	            }

	            break;
	        case 13:
	        case 14:
	        case 15:
	        case 16:
	        case 17:
	        case 18:
	            this.enterOuterAlt(localctx, 2);
	            this.state = 128;
	            this.alignment();
	            this.state = 129;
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
	    this.enterRule(localctx, 26, VellumParser.RULE_direction);
	    var _la = 0;
	    try {
	        this.enterOuterAlt(localctx, 1);
	        this.state = 133;
	        _la = this._input.LA(1);
	        if(!((((_la) & ~0x1f) === 0 && ((1 << _la) & 7680) !== 0))) {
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
	    this.enterRule(localctx, 28, VellumParser.RULE_alignment);
	    var _la = 0;
	    try {
	        this.enterOuterAlt(localctx, 1);
	        this.state = 135;
	        _la = this._input.LA(1);
	        if(!((((_la) & ~0x1f) === 0 && ((1 << _la) & 516096) !== 0))) {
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
	    this.enterRule(localctx, 30, VellumParser.RULE_gap);
	    try {
	        this.enterOuterAlt(localctx, 1);
	        this.state = 137;
	        this.match(VellumParser.T__18);
	        this.state = 138;
	        this.match(VellumParser.T__7);
	        this.state = 139;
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
VellumParser.AXIS = 20;
VellumParser.HEX = 21;
VellumParser.NUMBER = 22;
VellumParser.ID = 23;
VellumParser.STRING = 24;
VellumParser.LINE_COMMENT = 25;
VellumParser.WS = 26;
VellumParser.SOURCE = 27;

VellumParser.RULE_diagram = 0;
VellumParser.RULE_statement = 1;
VellumParser.RULE_themeDecl = 2;
VellumParser.RULE_themeKind = 3;
VellumParser.RULE_personDecl = 4;
VellumParser.RULE_containerDecl = 5;
VellumParser.RULE_systemDecl = 6;
VellumParser.RULE_relationshipDecl = 7;
VellumParser.RULE_property = 8;
VellumParser.RULE_attribute = 9;
VellumParser.RULE_value = 10;
VellumParser.RULE_placement = 11;
VellumParser.RULE_relation = 12;
VellumParser.RULE_direction = 13;
VellumParser.RULE_alignment = 14;
VellumParser.RULE_gap = 15;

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
VellumParser.RelationshipDeclContext = RelationshipDeclContext; 
VellumParser.PropertyContext = PropertyContext; 
VellumParser.AttributeContext = AttributeContext; 
VellumParser.ValueContext = ValueContext; 
VellumParser.PlacementContext = PlacementContext; 
VellumParser.RelationContext = RelationContext; 
VellumParser.DirectionContext = DirectionContext; 
VellumParser.AlignmentContext = AlignmentContext; 
VellumParser.GapContext = GapContext; 
