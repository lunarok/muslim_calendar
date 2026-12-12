var M=globalThis,P=M.ShadowRoot&&(M.ShadyCSS===void 0||M.ShadyCSS.nativeShadow)&&"adoptedStyleSheets"in Document.prototype&&"replace"in CSSStyleSheet.prototype,O=Symbol(),X=new WeakMap,E=class{constructor(t,e,s){if(this._$cssResult$=!0,s!==O)throw Error("CSSResult is not constructable. Use `unsafeCSS` or `css` instead.");this.cssText=t,this.t=e}get styleSheet(){let t=this.o,e=this.t;if(P&&t===void 0){let s=e!==void 0&&e.length===1;s&&(t=X.get(e)),t===void 0&&((this.o=t=new CSSStyleSheet).replaceSync(this.cssText),s&&X.set(e,t))}return t}toString(){return this.cssText}},tt=i=>new E(typeof i=="string"?i:i+"",void 0,O),L=(i,...t)=>{let e=i.length===1?i[0]:t.reduce((s,a,n)=>s+(r=>{if(r._$cssResult$===!0)return r.cssText;if(typeof r=="number")return r;throw Error("Value passed to 'css' function must be a 'css' function result: "+r+". Use 'unsafeCSS' to pass non-literal values, but take care to ensure page security.")})(a)+i[n+1],i[0]);return new E(e,i,O)},et=(i,t)=>{if(P)i.adoptedStyleSheets=t.map(e=>e instanceof CSSStyleSheet?e:e.styleSheet);else for(let e of t){let s=document.createElement("style"),a=M.litNonce;a!==void 0&&s.setAttribute("nonce",a),s.textContent=e.cssText,i.appendChild(s)}},I=P?i=>i:i=>i instanceof CSSStyleSheet?(t=>{let e="";for(let s of t.cssRules)e+=s.cssText;return tt(e)})(i):i;var{is:Et,defineProperty:Ct,getOwnPropertyDescriptor:kt,getOwnPropertyNames:jt,getOwnPropertySymbols:Tt,getPrototypeOf:Ht}=Object,q=globalThis,st=q.trustedTypes,Rt=st?st.emptyScript:"",Nt=q.reactiveElementPolyfillSupport,C=(i,t)=>i,z={toAttribute(i,t){switch(t){case Boolean:i=i?Rt:null;break;case Object:case Array:i=i==null?i:JSON.stringify(i)}return i},fromAttribute(i,t){let e=i;switch(t){case Boolean:e=i!==null;break;case Number:e=i===null?null:Number(i);break;case Object:case Array:try{e=JSON.parse(i)}catch{e=null}}return e}},it=(i,t)=>!Et(i,t),at={attribute:!0,type:String,converter:z,reflect:!1,useDefault:!1,hasChanged:it};Symbol.metadata??=Symbol("metadata"),q.litPropertyMetadata??=new WeakMap;var m=class extends HTMLElement{static addInitializer(t){this._$Ei(),(this.l??=[]).push(t)}static get observedAttributes(){return this.finalize(),this._$Eh&&[...this._$Eh.keys()]}static createProperty(t,e=at){if(e.state&&(e.attribute=!1),this._$Ei(),this.prototype.hasOwnProperty(t)&&((e=Object.create(e)).wrapped=!0),this.elementProperties.set(t,e),!e.noAccessor){let s=Symbol(),a=this.getPropertyDescriptor(t,s,e);a!==void 0&&Ct(this.prototype,t,a)}}static getPropertyDescriptor(t,e,s){let{get:a,set:n}=kt(this.prototype,t)??{get(){return this[e]},set(r){this[e]=r}};return{get:a,set(r){let h=a?.call(this);n?.call(this,r),this.requestUpdate(t,h,s)},configurable:!0,enumerable:!0}}static getPropertyOptions(t){return this.elementProperties.get(t)??at}static _$Ei(){if(this.hasOwnProperty(C("elementProperties")))return;let t=Ht(this);t.finalize(),t.l!==void 0&&(this.l=[...t.l]),this.elementProperties=new Map(t.elementProperties)}static finalize(){if(this.hasOwnProperty(C("finalized")))return;if(this.finalized=!0,this._$Ei(),this.hasOwnProperty(C("properties"))){let e=this.properties,s=[...jt(e),...Tt(e)];for(let a of s)this.createProperty(a,e[a])}let t=this[Symbol.metadata];if(t!==null){let e=litPropertyMetadata.get(t);if(e!==void 0)for(let[s,a]of e)this.elementProperties.set(s,a)}this._$Eh=new Map;for(let[e,s]of this.elementProperties){let a=this._$Eu(e,s);a!==void 0&&this._$Eh.set(a,e)}this.elementStyles=this.finalizeStyles(this.styles)}static finalizeStyles(t){let e=[];if(Array.isArray(t)){let s=new Set(t.flat(1/0).reverse());for(let a of s)e.unshift(I(a))}else t!==void 0&&e.push(I(t));return e}static _$Eu(t,e){let s=e.attribute;return s===!1?void 0:typeof s=="string"?s:typeof t=="string"?t.toLowerCase():void 0}constructor(){super(),this._$Ep=void 0,this.isUpdatePending=!1,this.hasUpdated=!1,this._$Em=null,this._$Ev()}_$Ev(){this._$ES=new Promise(t=>this.enableUpdating=t),this._$AL=new Map,this._$E_(),this.requestUpdate(),this.constructor.l?.forEach(t=>t(this))}addController(t){(this._$EO??=new Set).add(t),this.renderRoot!==void 0&&this.isConnected&&t.hostConnected?.()}removeController(t){this._$EO?.delete(t)}_$E_(){let t=new Map,e=this.constructor.elementProperties;for(let s of e.keys())this.hasOwnProperty(s)&&(t.set(s,this[s]),delete this[s]);t.size>0&&(this._$Ep=t)}createRenderRoot(){let t=this.shadowRoot??this.attachShadow(this.constructor.shadowRootOptions);return et(t,this.constructor.elementStyles),t}connectedCallback(){this.renderRoot??=this.createRenderRoot(),this.enableUpdating(!0),this._$EO?.forEach(t=>t.hostConnected?.())}enableUpdating(t){}disconnectedCallback(){this._$EO?.forEach(t=>t.hostDisconnected?.())}attributeChangedCallback(t,e,s){this._$AK(t,s)}_$ET(t,e){let s=this.constructor.elementProperties.get(t),a=this.constructor._$Eu(t,s);if(a!==void 0&&s.reflect===!0){let n=(s.converter?.toAttribute!==void 0?s.converter:z).toAttribute(e,s.type);this._$Em=t,n==null?this.removeAttribute(a):this.setAttribute(a,n),this._$Em=null}}_$AK(t,e){let s=this.constructor,a=s._$Eh.get(t);if(a!==void 0&&this._$Em!==a){let n=s.getPropertyOptions(a),r=typeof n.converter=="function"?{fromAttribute:n.converter}:n.converter?.fromAttribute!==void 0?n.converter:z;this._$Em=a;let h=r.fromAttribute(e,n.type);this[a]=h??this._$Ej?.get(a)??h,this._$Em=null}}requestUpdate(t,e,s,a=!1,n){if(t!==void 0){let r=this.constructor;if(a===!1&&(n=this[t]),s??=r.getPropertyOptions(t),!((s.hasChanged??it)(n,e)||s.useDefault&&s.reflect&&n===this._$Ej?.get(t)&&!this.hasAttribute(r._$Eu(t,s))))return;this.C(t,e,s)}this.isUpdatePending===!1&&(this._$ES=this._$EP())}C(t,e,{useDefault:s,reflect:a,wrapped:n},r){s&&!(this._$Ej??=new Map).has(t)&&(this._$Ej.set(t,r??e??this[t]),n!==!0||r!==void 0)||(this._$AL.has(t)||(this.hasUpdated||s||(e=void 0),this._$AL.set(t,e)),a===!0&&this._$Em!==t&&(this._$Eq??=new Set).add(t))}async _$EP(){this.isUpdatePending=!0;try{await this._$ES}catch(e){Promise.reject(e)}let t=this.scheduleUpdate();return t!=null&&await t,!this.isUpdatePending}scheduleUpdate(){return this.performUpdate()}performUpdate(){if(!this.isUpdatePending)return;if(!this.hasUpdated){if(this.renderRoot??=this.createRenderRoot(),this._$Ep){for(let[a,n]of this._$Ep)this[a]=n;this._$Ep=void 0}let s=this.constructor.elementProperties;if(s.size>0)for(let[a,n]of s){let{wrapped:r}=n,h=this[a];r!==!0||this._$AL.has(a)||h===void 0||this.C(a,void 0,n,h)}}let t=!1,e=this._$AL;try{t=this.shouldUpdate(e),t?(this.willUpdate(e),this._$EO?.forEach(s=>s.hostUpdate?.()),this.update(e)):this._$EM()}catch(s){throw t=!1,this._$EM(),s}t&&this._$AE(e)}willUpdate(t){}_$AE(t){this._$EO?.forEach(e=>e.hostUpdated?.()),this.hasUpdated||(this.hasUpdated=!0,this.firstUpdated(t)),this.updated(t)}_$EM(){this._$AL=new Map,this.isUpdatePending=!1}get updateComplete(){return this.getUpdateComplete()}getUpdateComplete(){return this._$ES}shouldUpdate(t){return!0}update(t){this._$Eq&&=this._$Eq.forEach(e=>this._$ET(e,this[e])),this._$EM()}updated(t){}firstUpdated(t){}};m.elementStyles=[],m.shadowRootOptions={mode:"open"},m[C("elementProperties")]=new Map,m[C("finalized")]=new Map,Nt?.({ReactiveElement:m}),(q.reactiveElementVersions??=[]).push("2.1.2");var K=globalThis,nt=i=>i,D=K.trustedTypes,rt=D?D.createPolicy("lit-html",{createHTML:i=>i}):void 0,ut="$lit$",g=`lit$${Math.random().toFixed(9).slice(2)}$`,_t="?"+g,Mt=`<${_t}>`,b=document,j=()=>b.createComment(""),T=i=>i===null||typeof i!="object"&&typeof i!="function",Z=Array.isArray,Pt=i=>Z(i)||typeof i?.[Symbol.iterator]=="function",W=`[ 	
\f\r]`,k=/<(?:(!--|\/[^a-zA-Z])|(\/?[a-zA-Z][^>\s]*)|(\/?$))/g,ot=/-->/g,ht=/>/g,y=RegExp(`>|${W}(?:([^\\s"'>=/]+)(${W}*=${W}*(?:[^ 	
\f\r"'\`<>=]|("|')|))|$)`,"g"),lt=/'/g,dt=/"/g,pt=/^(?:script|style|textarea|title)$/i,Y=i=>(t,...e)=>({_$litType$:i,strings:t,values:e}),_=Y(1),mt=Y(2),Jt=Y(3),A=Symbol.for("lit-noChange"),d=Symbol.for("lit-nothing"),ct=new WeakMap,$=b.createTreeWalker(b,129);function ft(i,t){if(!Z(i)||!i.hasOwnProperty("raw"))throw Error("invalid template strings array");return rt!==void 0?rt.createHTML(t):t}var qt=(i,t)=>{let e=i.length-1,s=[],a,n=t===2?"<svg>":t===3?"<math>":"",r=k;for(let h=0;h<e;h++){let o=i[h],l,u,c=-1,p=0;for(;p<o.length&&(r.lastIndex=p,u=r.exec(o),u!==null);)p=r.lastIndex,r===k?u[1]==="!--"?r=ot:u[1]!==void 0?r=ht:u[2]!==void 0?(pt.test(u[2])&&(a=RegExp("</"+u[2],"g")),r=y):u[3]!==void 0&&(r=y):r===y?u[0]===">"?(r=a??k,c=-1):u[1]===void 0?c=-2:(c=r.lastIndex-u[2].length,l=u[1],r=u[3]===void 0?y:u[3]==='"'?dt:lt):r===dt||r===lt?r=y:r===ot||r===ht?r=k:(r=y,a=void 0);let f=r===y&&i[h+1].startsWith("/>")?" ":"";n+=r===k?o+Mt:c>=0?(s.push(l),o.slice(0,c)+ut+o.slice(c)+g+f):o+g+(c===-2?h:f)}return[ft(i,n+(i[e]||"<?>")+(t===2?"</svg>":t===3?"</math>":"")),s]},H=class i{constructor({strings:t,_$litType$:e},s){let a;this.parts=[];let n=0,r=0,h=t.length-1,o=this.parts,[l,u]=qt(t,e);if(this.el=i.createElement(l,s),$.currentNode=this.el.content,e===2||e===3){let c=this.el.content.firstChild;c.replaceWith(...c.childNodes)}for(;(a=$.nextNode())!==null&&o.length<h;){if(a.nodeType===1){if(a.hasAttributes())for(let c of a.getAttributeNames())if(c.endsWith(ut)){let p=u[r++],f=a.getAttribute(c).split(g),N=/([.?@])?(.*)/.exec(p);o.push({type:1,index:n,name:N[2],strings:f,ctor:N[1]==="."?F:N[1]==="?"?J:N[1]==="@"?Q:x}),a.removeAttribute(c)}else c.startsWith(g)&&(o.push({type:6,index:n}),a.removeAttribute(c));if(pt.test(a.tagName)){let c=a.textContent.split(g),p=c.length-1;if(p>0){a.textContent=D?D.emptyScript:"";for(let f=0;f<p;f++)a.append(c[f],j()),$.nextNode(),o.push({type:2,index:++n});a.append(c[p],j())}}}else if(a.nodeType===8)if(a.data===_t)o.push({type:2,index:n});else{let c=-1;for(;(c=a.data.indexOf(g,c+1))!==-1;)o.push({type:7,index:n}),c+=g.length-1}n++}}static createElement(t,e){let s=b.createElement("template");return s.innerHTML=t,s}};function w(i,t,e=i,s){if(t===A)return t;let a=s!==void 0?e._$Co?.[s]:e._$Cl,n=T(t)?void 0:t._$litDirective$;return a?.constructor!==n&&(a?._$AO?.(!1),n===void 0?a=void 0:(a=new n(i),a._$AT(i,e,s)),s!==void 0?(e._$Co??=[])[s]=a:e._$Cl=a),a!==void 0&&(t=w(i,a._$AS(i,t.values),a,s)),t}var B=class{constructor(t,e){this._$AV=[],this._$AN=void 0,this._$AD=t,this._$AM=e}get parentNode(){return this._$AM.parentNode}get _$AU(){return this._$AM._$AU}u(t){let{el:{content:e},parts:s}=this._$AD,a=(t?.creationScope??b).importNode(e,!0);$.currentNode=a;let n=$.nextNode(),r=0,h=0,o=s[0];for(;o!==void 0;){if(r===o.index){let l;o.type===2?l=new R(n,n.nextSibling,this,t):o.type===1?l=new o.ctor(n,o.name,o.strings,this,t):o.type===6&&(l=new V(n,this,t)),this._$AV.push(l),o=s[++h]}r!==o?.index&&(n=$.nextNode(),r++)}return $.currentNode=b,a}p(t){let e=0;for(let s of this._$AV)s!==void 0&&(s.strings!==void 0?(s._$AI(t,s,e),e+=s.strings.length-2):s._$AI(t[e])),e++}},R=class i{get _$AU(){return this._$AM?._$AU??this._$Cv}constructor(t,e,s,a){this.type=2,this._$AH=d,this._$AN=void 0,this._$AA=t,this._$AB=e,this._$AM=s,this.options=a,this._$Cv=a?.isConnected??!0}get parentNode(){let t=this._$AA.parentNode,e=this._$AM;return e!==void 0&&t?.nodeType===11&&(t=e.parentNode),t}get startNode(){return this._$AA}get endNode(){return this._$AB}_$AI(t,e=this){t=w(this,t,e),T(t)?t===d||t==null||t===""?(this._$AH!==d&&this._$AR(),this._$AH=d):t!==this._$AH&&t!==A&&this._(t):t._$litType$!==void 0?this.$(t):t.nodeType!==void 0?this.T(t):Pt(t)?this.k(t):this._(t)}O(t){return this._$AA.parentNode.insertBefore(t,this._$AB)}T(t){this._$AH!==t&&(this._$AR(),this._$AH=this.O(t))}_(t){this._$AH!==d&&T(this._$AH)?this._$AA.nextSibling.data=t:this.T(b.createTextNode(t)),this._$AH=t}$(t){let{values:e,_$litType$:s}=t,a=typeof s=="number"?this._$AC(t):(s.el===void 0&&(s.el=H.createElement(ft(s.h,s.h[0]),this.options)),s);if(this._$AH?._$AD===a)this._$AH.p(e);else{let n=new B(a,this),r=n.u(this.options);n.p(e),this.T(r),this._$AH=n}}_$AC(t){let e=ct.get(t.strings);return e===void 0&&ct.set(t.strings,e=new H(t)),e}k(t){Z(this._$AH)||(this._$AH=[],this._$AR());let e=this._$AH,s,a=0;for(let n of t)a===e.length?e.push(s=new i(this.O(j()),this.O(j()),this,this.options)):s=e[a],s._$AI(n),a++;a<e.length&&(this._$AR(s&&s._$AB.nextSibling,a),e.length=a)}_$AR(t=this._$AA.nextSibling,e){for(this._$AP?.(!1,!0,e);t!==this._$AB;){let s=nt(t).nextSibling;nt(t).remove(),t=s}}setConnected(t){this._$AM===void 0&&(this._$Cv=t,this._$AP?.(t))}},x=class{get tagName(){return this.element.tagName}get _$AU(){return this._$AM._$AU}constructor(t,e,s,a,n){this.type=1,this._$AH=d,this._$AN=void 0,this.element=t,this.name=e,this._$AM=a,this.options=n,s.length>2||s[0]!==""||s[1]!==""?(this._$AH=Array(s.length-1).fill(new String),this.strings=s):this._$AH=d}_$AI(t,e=this,s,a){let n=this.strings,r=!1;if(n===void 0)t=w(this,t,e,0),r=!T(t)||t!==this._$AH&&t!==A,r&&(this._$AH=t);else{let h=t,o,l;for(t=n[0],o=0;o<n.length-1;o++)l=w(this,h[s+o],e,o),l===A&&(l=this._$AH[o]),r||=!T(l)||l!==this._$AH[o],l===d?t=d:t!==d&&(t+=(l??"")+n[o+1]),this._$AH[o]=l}r&&!a&&this.j(t)}j(t){t===d?this.element.removeAttribute(this.name):this.element.setAttribute(this.name,t??"")}},F=class extends x{constructor(){super(...arguments),this.type=3}j(t){this.element[this.name]=t===d?void 0:t}},J=class extends x{constructor(){super(...arguments),this.type=4}j(t){this.element.toggleAttribute(this.name,!!t&&t!==d)}},Q=class extends x{constructor(t,e,s,a,n){super(t,e,s,a,n),this.type=5}_$AI(t,e=this){if((t=w(this,t,e,0)??d)===A)return;let s=this._$AH,a=t===d&&s!==d||t.capture!==s.capture||t.once!==s.once||t.passive!==s.passive,n=t!==d&&(s===d||a);a&&this.element.removeEventListener(this.name,this,s),n&&this.element.addEventListener(this.name,this,t),this._$AH=t}handleEvent(t){typeof this._$AH=="function"?this._$AH.call(this.options?.host??this.element,t):this._$AH.handleEvent(t)}},V=class{constructor(t,e,s){this.element=t,this.type=6,this._$AN=void 0,this._$AM=e,this.options=s}get _$AU(){return this._$AM._$AU}_$AI(t){w(this,t)}};var Dt=K.litHtmlPolyfillSupport;Dt?.(H,R),(K.litHtmlVersions??=[]).push("3.3.3");var gt=(i,t,e)=>{let s=e?.renderBefore??t,a=s._$litPart$;if(a===void 0){let n=e?.renderBefore??null;s._$litPart$=a=new R(t.insertBefore(j(),n),n,void 0,e??{})}return a._$AI(i),a};var G=globalThis,v=class extends m{constructor(){super(...arguments),this.renderOptions={host:this},this._$Do=void 0}createRenderRoot(){let t=super.createRenderRoot();return this.renderOptions.renderBefore??=t.firstChild,t}update(t){let e=this.render();this.hasUpdated||(this.renderOptions.isConnected=this.isConnected),super.update(t),this._$Do=gt(e,this.renderRoot,this.renderOptions)}connectedCallback(){super.connectedCallback(),this._$Do?.setConnected(!0)}disconnectedCallback(){super.disconnectedCallback(),this._$Do?.setConnected(!1)}render(){return A}};v._$litElement$=!0,v.finalized=!0,G.litElementHydrateSupport?.({LitElement:v});var Ut=G.litElementPolyfillSupport;Ut?.({LitElement:v});(G.litElementVersions??=[]).push("4.2.2");var vt={description:"Prayer times, Hijri date, next Islamic events and Qibla compass.",fajr:"Fajr",shuruq:"Sunrise",dhuhr:"Dhuhr",asr:"Asr",maghrib:"Maghrib",isha:"Isha",hijri_date:"Hijri date",next_events:"Next events",qibla:"Qibla",next_prayer:"{prayer} in {time}",minutes:"{m} min",hours:"{h} h {m}",today:"Today",tomorrow:"Tomorrow",not_found:"No Muslim Calendar device found. Add the integration first.",device:"Location (default: the first one)",show_clock:"Show the clock",show_events:"Show the next events",show_qibla:"Show the Qibla compass",ah:"AH","month.1":"Muharram","month.2":"Safar","month.3":"Rabi al-Awwal","month.4":"Rabi al-Akhir","month.5":"Jumada al-Awwal","month.6":"Jumada al-Akhir","month.7":"Rajab","month.8":"Sha'ban","month.9":"Ramadan","month.10":"Shawwal","month.11":"Dhu al-Qa'dah","month.12":"Dhu al-Hijjah","event.islamic_new_year":"Islamic New Year","event.ashura":"Ashura","event.mawlid_al_nabi":"Mawlid al-Nabi","event.al_isra_wal_miraj":"Al-Isra wal-Miraj","event.laylat_al_barahah":"Laylat al-Bara'ah","event.first_day_of_ramadan":"First day of Ramadan","event.last_10_nights_of_ramadan":"Last 10 nights of Ramadan","event.laylat_al_qadr":"Laylat al-Qadr","event.eid_al_fitr":"Eid al-Fitr","event.10_most_blessed_days":"First 10 days of Dhu al-Hijjah","event.day_of_arafat":"Day of Arafat","event.eid_al_adha":"Eid al-Adha","event.tasua":"Tasu'a","event.day_of_tarwiyah":"Day of Tarwiyah","event.days_of_tashriq":"Days of Tashriq","event.white_days":"White days","event.monday_fast":"Monday fast","event.thursday_fast":"Thursday fast","event.six_days_of_shawwal":"Six days of Shawwal","event.odd_night":"Odd night"},yt={en:vt,fr:{description:"Heures de pri\xE8re, date h\xE9girienne, prochains \xE9v\xE9nements islamiques et boussole de la qibla.",fajr:"Fajr",shuruq:"Chourouq",dhuhr:"Dhuhr",asr:"Asr",maghrib:"Maghrib",isha:"Isha",hijri_date:"Date h\xE9girienne",next_events:"Prochains \xE9v\xE9nements",qibla:"Qibla",next_prayer:"{prayer} dans {time}",minutes:"{m} min",hours:"{h} h {m}",today:"Aujourd'hui",tomorrow:"Demain",not_found:"Aucun appareil Muslim Calendar trouv\xE9. Ajoutez d'abord l'int\xE9gration.",device:"Lieu (par d\xE9faut : le premier)",show_clock:"Afficher l'horloge",show_events:"Afficher les prochains \xE9v\xE9nements",show_qibla:"Afficher la boussole de la qibla",ah:"H","month.1":"Mouharram","month.2":"Safar","month.3":"Rabi al-Awwal","month.4":"Rabi al-Akhir","month.5":"Joumada al-Oula","month.6":"Joumada al-Akhira","month.7":"Rajab","month.8":"Chaabane","month.9":"Ramadan","month.10":"Chawwal","month.11":"Dhou al-Qi'da","month.12":"Dhou al-Hijja","event.islamic_new_year":"Nouvel an h\xE9girien","event.ashura":"Achoura","event.mawlid_al_nabi":"Mawlid","event.al_isra_wal_miraj":"Isra et Mi'raj","event.laylat_al_barahah":"Nuit du milieu de Chaabane","event.first_day_of_ramadan":"D\xE9but du Ramadan","event.last_10_nights_of_ramadan":"Dix derni\xE8res nuits du Ramadan","event.laylat_al_qadr":"Laylat al-Qadr","event.eid_al_fitr":"A\xEFd al-Fitr","event.10_most_blessed_days":"Dix premiers jours de Dhou al-Hijja","event.day_of_arafat":"Jour d'Arafat","event.eid_al_adha":"A\xEFd al-Adha","event.tasua":"Tasu'a","event.day_of_tarwiyah":"Jour de Tarwiya","event.days_of_tashriq":"Jours de Tachriq","event.white_days":"Jours blancs","event.monday_fast":"Je\xFBne du lundi","event.thursday_fast":"Je\xFBne du jeudi","event.six_days_of_shawwal":"Six jours de Chawwal","event.odd_night":"Nuit impaire"},id:{description:"Jadwal salat, tanggal Hijriah, hari besar Islam berikutnya, dan kompas kiblat.",fajr:"Subuh",shuruq:"Terbit",dhuhr:"Zuhur",asr:"Asar",maghrib:"Magrib",isha:"Isya",hijri_date:"Tanggal Hijriah",next_events:"Hari besar berikutnya",qibla:"Kiblat",next_prayer:"{prayer} dalam {time}",minutes:"{m} menit",hours:"{h} jam {m} menit",today:"Hari ini",tomorrow:"Besok",not_found:"Perangkat Muslim Calendar tidak ditemukan. Tambahkan integrasinya terlebih dahulu.",device:"Lokasi (bawaan: yang pertama)",show_clock:"Tampilkan jam",show_events:"Tampilkan hari besar berikutnya",show_qibla:"Tampilkan kompas kiblat",ah:"H","month.1":"Muharram","month.2":"Safar","month.3":"Rabiulawal","month.4":"Rabiulakhir","month.5":"Jumadilawal","month.6":"Jumadilakhir","month.7":"Rajab","month.8":"Syakban","month.9":"Ramadan","month.10":"Syawal","month.11":"Zulkaidah","month.12":"Zulhijah","event.islamic_new_year":"Tahun Baru Islam","event.ashura":"Asyura","event.mawlid_al_nabi":"Maulid Nabi","event.al_isra_wal_miraj":"Isra Mikraj","event.laylat_al_barahah":"Nisfu Syakban","event.first_day_of_ramadan":"Awal Ramadan","event.last_10_nights_of_ramadan":"Sepuluh malam terakhir Ramadan","event.laylat_al_qadr":"Lailatulqadar","event.eid_al_fitr":"Idulfitri","event.10_most_blessed_days":"Sepuluh hari pertama Zulhijah","event.day_of_arafat":"Hari Arafah","event.eid_al_adha":"Iduladha","event.tasua":"Tasua","event.day_of_tarwiyah":"Hari Tarwiyah","event.days_of_tashriq":"Hari Tasyrik","event.white_days":"Ayyamul Bidh","event.monday_fast":"Puasa Senin","event.thursday_fast":"Puasa Kamis","event.six_days_of_shawwal":"Puasa Syawal","event.odd_night":"Malam ganjil"},ar:{description:"\u0645\u0648\u0627\u0642\u064A\u062A \u0627\u0644\u0635\u0644\u0627\u0629 \u0648\u0627\u0644\u062A\u0627\u0631\u064A\u062E \u0627\u0644\u0647\u062C\u0631\u064A \u0648\u0627\u0644\u0645\u0646\u0627\u0633\u0628\u0627\u062A \u0627\u0644\u0625\u0633\u0644\u0627\u0645\u064A\u0629 \u0627\u0644\u0642\u0627\u062F\u0645\u0629 \u0648\u0628\u0648\u0635\u0644\u0629 \u0627\u0644\u0642\u0628\u0644\u0629.",fajr:"\u0627\u0644\u0641\u062C\u0631",shuruq:"\u0627\u0644\u0634\u0631\u0648\u0642",dhuhr:"\u0627\u0644\u0638\u0647\u0631",asr:"\u0627\u0644\u0639\u0635\u0631",maghrib:"\u0627\u0644\u0645\u063A\u0631\u0628",isha:"\u0627\u0644\u0639\u0634\u0627\u0621",hijri_date:"\u0627\u0644\u062A\u0627\u0631\u064A\u062E \u0627\u0644\u0647\u062C\u0631\u064A",next_events:"\u0627\u0644\u0645\u0646\u0627\u0633\u0628\u0627\u062A \u0627\u0644\u0642\u0627\u062F\u0645\u0629",qibla:"\u0627\u0644\u0642\u0628\u0644\u0629",next_prayer:"{prayer} \u0628\u0639\u062F {time}",minutes:"{m} \u062F\u0642\u064A\u0642\u0629",hours:"{h} \u0633 {m} \u062F",today:"\u0627\u0644\u064A\u0648\u0645",tomorrow:"\u063A\u062F\u0627\u064B",not_found:"\u0644\u0645 \u064A\u064F\u0639\u062B\u0631 \u0639\u0644\u0649 \u062C\u0647\u0627\u0632 \u0627\u0644\u062A\u0642\u0648\u064A\u0645 \u0627\u0644\u0625\u0633\u0644\u0627\u0645\u064A. \u0623\u0636\u0641 \u0627\u0644\u062A\u0643\u0627\u0645\u0644 \u0623\u0648\u0644\u0627\u064B.",device:"\u0627\u0644\u0645\u0648\u0642\u0639 (\u0627\u0641\u062A\u0631\u0627\u0636\u064A\u0627\u064B: \u0627\u0644\u0623\u0648\u0644)",show_clock:"\u0625\u0638\u0647\u0627\u0631 \u0627\u0644\u0633\u0627\u0639\u0629",show_events:"\u0625\u0638\u0647\u0627\u0631 \u0627\u0644\u0645\u0646\u0627\u0633\u0628\u0627\u062A \u0627\u0644\u0642\u0627\u062F\u0645\u0629",show_qibla:"\u0625\u0638\u0647\u0627\u0631 \u0628\u0648\u0635\u0644\u0629 \u0627\u0644\u0642\u0628\u0644\u0629",ah:"\u0647\u0640","month.1":"\u0645\u062D\u0631\u0645","month.2":"\u0635\u0641\u0631","month.3":"\u0631\u0628\u064A\u0639 \u0627\u0644\u0623\u0648\u0644","month.4":"\u0631\u0628\u064A\u0639 \u0627\u0644\u0622\u062E\u0631","month.5":"\u062C\u0645\u0627\u062F\u0649 \u0627\u0644\u0623\u0648\u0644\u0649","month.6":"\u062C\u0645\u0627\u062F\u0649 \u0627\u0644\u0622\u062E\u0631\u0629","month.7":"\u0631\u062C\u0628","month.8":"\u0634\u0639\u0628\u0627\u0646","month.9":"\u0631\u0645\u0636\u0627\u0646","month.10":"\u0634\u0648\u0627\u0644","month.11":"\u0630\u0648 \u0627\u0644\u0642\u0639\u062F\u0629","month.12":"\u0630\u0648 \u0627\u0644\u062D\u062C\u0629","event.islamic_new_year":"\u0631\u0623\u0633 \u0627\u0644\u0633\u0646\u0629 \u0627\u0644\u0647\u062C\u0631\u064A\u0629","event.ashura":"\u0639\u0627\u0634\u0648\u0631\u0627\u0621","event.mawlid_al_nabi":"\u0627\u0644\u0645\u0648\u0644\u062F \u0627\u0644\u0646\u0628\u0648\u064A","event.al_isra_wal_miraj":"\u0627\u0644\u0625\u0633\u0631\u0627\u0621 \u0648\u0627\u0644\u0645\u0639\u0631\u0627\u062C","event.laylat_al_barahah":"\u0644\u064A\u0644\u0629 \u0627\u0644\u0646\u0635\u0641 \u0645\u0646 \u0634\u0639\u0628\u0627\u0646","event.first_day_of_ramadan":"\u0623\u0648\u0644 \u0631\u0645\u0636\u0627\u0646","event.last_10_nights_of_ramadan":"\u0627\u0644\u0639\u0634\u0631 \u0627\u0644\u0623\u0648\u0627\u062E\u0631 \u0645\u0646 \u0631\u0645\u0636\u0627\u0646","event.laylat_al_qadr":"\u0644\u064A\u0644\u0629 \u0627\u0644\u0642\u062F\u0631","event.eid_al_fitr":"\u0639\u064A\u062F \u0627\u0644\u0641\u0637\u0631","event.10_most_blessed_days":"\u0627\u0644\u0639\u0634\u0631 \u0627\u0644\u0623\u0648\u0627\u0626\u0644 \u0645\u0646 \u0630\u064A \u0627\u0644\u062D\u062C\u0629","event.day_of_arafat":"\u064A\u0648\u0645 \u0639\u0631\u0641\u0629","event.eid_al_adha":"\u0639\u064A\u062F \u0627\u0644\u0623\u0636\u062D\u0649","event.tasua":"\u062A\u0627\u0633\u0648\u0639\u0627\u0621","event.day_of_tarwiyah":"\u064A\u0648\u0645 \u0627\u0644\u062A\u0631\u0648\u064A\u0629","event.days_of_tashriq":"\u0623\u064A\u0627\u0645 \u0627\u0644\u062A\u0634\u0631\u064A\u0642","event.white_days":"\u0627\u0644\u0623\u064A\u0627\u0645 \u0627\u0644\u0628\u064A\u0636","event.monday_fast":"\u0635\u064A\u0627\u0645 \u0627\u0644\u0627\u062B\u0646\u064A\u0646","event.thursday_fast":"\u0635\u064A\u0627\u0645 \u0627\u0644\u062E\u0645\u064A\u0633","event.six_days_of_shawwal":"\u0633\u062A \u0645\u0646 \u0634\u0648\u0627\u0644","event.odd_night":"\u0644\u064A\u0644\u0629 \u0648\u062A\u0631"},ms:{shuruq:"Matahari Terbit",dhuhr:"Zuhur",asr:"Asar",isha:"Isyak",hijri_date:"Tarikh Hijri",next_events:"Acara akan datang",qibla:"Kiblat"},de:{fajr:"Fadschr",shuruq:"Sonnenaufgang",isha:"Ischa",hijri_date:"Hidschri-Datum",next_events:"N\xE4chste Ereignisse",qibla:"Qibla"},tr:{fajr:"Sabah",shuruq:"G\xFCne\u015F",dhuhr:"\xD6\u011Fle",asr:"\u0130kindi",maghrib:"Ak\u015Fam",isha:"Yats\u0131",hijri_date:"Hicri tarih",next_events:"Sonraki etkinlikler",qibla:"K\u0131ble"},zh:{fajr:"\u6668\u793C",shuruq:"\u65E5\u51FA",dhuhr:"\u664C\u793C",asr:"\u6661\u793C",maghrib:"\u660F\u793C",isha:"\u5BB5\u793C",hijri_date:"\u5E0C\u5409\u6765\u5386\u65E5\u671F",next_events:"\u4E0B\u4E00\u4E2A\u8282\u65E5",qibla:"\u671D\u5411"},it:{shuruq:"Alba",hijri_date:"Data Hijri",next_events:"Prossimi eventi",qibla:"Qibla"},es:{fajr:"Fayr",shuruq:"Amanecer",hijri_date:"Fecha Hijri",next_events:"Pr\xF3ximos eventos",qibla:"Qibla"},ur:{fajr:"\u0641\u062C\u0631",shuruq:"\u0637\u0644\u0648\u0639 \u0622\u0641\u062A\u0627\u0628",dhuhr:"\u0638\u06C1\u0631",asr:"\u0639\u0635\u0631",maghrib:"\u0645\u063A\u0631\u0628",isha:"\u0639\u0634\u0627\u0621",hijri_date:"\u06C1\u062C\u0631\u06CC \u062A\u0627\u0631\u06CC\u062E",next_events:"\u0627\u06AF\u0644\u06D2 \u0648\u0627\u0642\u0639\u0627\u062A",qibla:"\u0642\u0628\u0644\u06C1"},fa:{fajr:"\u0635\u0628\u062D",shuruq:"\u0637\u0644\u0648\u0639",dhuhr:"\u0638\u0647\u0631",asr:"\u0639\u0635\u0631",maghrib:"\u0645\u063A\u0631\u0628",isha:"\u0639\u0634\u0627",hijri_date:"\u062A\u0627\u0631\u06CC\u062E \u0647\u062C\u0631\u06CC",next_events:"\u0631\u0648\u06CC\u062F\u0627\u062F\u0647\u0627\u06CC \u0628\u0639\u062F\u06CC",qibla:"\u0642\u0628\u0644\u0647"}};function $t(i){let t=(i??"en").toLowerCase().split(/[-_]/)[0];return t in yt?t:"en"}function U(i,t,e={}){return(yt[$t(i)][t]??vt[t]??t).replace(/\{(\w+)\}/g,(a,n)=>e[n]??"")}function bt(i){return["ar","ur","fa"].includes($t(i))}var xt="muslim_calendar",Ot=["fajr","shuruq","dhuhr","asr","maghrib","isha"],Lt=new Set(["fajr","dhuhr","asr","maghrib","isha"]);function At(i,t){let e={},s=Object.values(i.entities??{}).filter(n=>n.platform===xt),a=t||s.find(n=>n.device_id)?.device_id;for(let n of s)a&&n.device_id!==a||n.translation_key&&!(n.translation_key in e)&&(e[n.translation_key]=n.entity_id);return e}function wt(i){if(!i||i==="unknown"||i==="unavailable")return;let t=new Date(i);return isNaN(t.getTime())?void 0:t}function It(i){return["N","NNE","NE","ENE","E","ESE","SE","SSE","S","SSW","SW","WSW","W","WNW","NW","NNW"][Math.round(i/22.5)%16]}var S=class extends v{setConfig(t){this._config=t}getCardSize(){return 4}getGridOptions(){return{columns:12,min_columns:6,rows:"auto"}}static getStubConfig(){return{}}static getConfigForm(){return{schema:[{name:"device",selector:{device:{integration:xt}}},{type:"grid",name:"",schema:[{name:"show_clock",selector:{boolean:{}}},{name:"show_events",selector:{boolean:{}}},{name:"show_qibla",selector:{boolean:{}}}]}],computeLabel:t=>U(St(),t.name)}}connectedCallback(){super.connectedCallback(),this._timer=window.setInterval(()=>this.requestUpdate(),3e4)}disconnectedCallback(){super.disconnectedCallback(),window.clearInterval(this._timer)}shouldUpdate(t){if(t.has("_config")||!t.has("hass"))return!0;let e=t.get("hass");return!e||!this.hass?!0:Object.values(At(this.hass,this._config?.device)).some(a=>e.states[a]!==this.hass.states[a])}get _lang(){return this.hass?.locale?.language??this.hass?.language}_t(t,e){return U(this._lang,t,e)}_time(t){if(!t)return"--:--";let e=this.hass?.locale?.time_format==="12";return t.toLocaleTimeString(this._lang,{hour:"2-digit",minute:"2-digit",hour12:e})}render(){if(!this._config||!this.hass)return d;let t=At(this.hass,this._config.device),e=l=>t[l]?this.hass.states[t[l]]:void 0;if(!Object.keys(t).length)return _`<ha-card><div class="empty">${this._t("not_found")}</div></ha-card>`;let s=new Date,a=Ot.map(l=>({key:l,at:wt(e(l)?.state)})),n=-1;a.forEach(({at:l},u)=>{l&&l<=s&&(n=u)});let r=e("next_prayer"),h=r?.attributes.next_prayer_key??"",o=wt(r?.attributes.next_prayer_timestamp);return _`
      <ha-card dir=${bt(this._lang)?"rtl":"ltr"}>
        <div class="card">
          <div class="prayers">
            ${a.map(({key:l,at:u},c)=>_`
                <div
                  class="prayer ${c===n?"current":""} ${l===h&&Lt.has(l)?"next":""}"
                >
                  <span class="label">${this._t(l)}</span>
                  <span class="time">${this._time(u)}</span>
                </div>
              `)}
          </div>
          ${o?this._renderNext(h,o,s):d}
          ${this._renderInfo(e("hijri_date"),s)}
          ${this._config.show_events===!1?d:this._renderEvents(e("events"),s)}
          ${this._config.show_qibla===!1?d:this._renderQibla(e("qibla_direction"))}
        </div>
      </ha-card>
    `}_renderNext(t,e,s){let a=Math.max(0,Math.ceil((e.getTime()-s.getTime())/6e4)),n=Math.floor(a/60),r=a%60,h=n?this._t("hours",{h:String(n),m:String(r).padStart(2,"0")}):this._t("minutes",{m:String(r)});return _`<div class="next-line">${this._t("next_prayer",{prayer:this._t(t),time:h})}</div>`}_renderInfo(t,e){let s=t?.state??"",a=t?.attributes.hijri_day,n=t?.attributes.hijri_month,r=t?.attributes.hijri_year;return a&&n&&r&&(s=`${a} ${this._t(`month.${n}`)} ${r} ${this._t("ah")}`),_`
      <div class="info">
        <div>
          <span class="section">${this._t("hijri_date")}</span>
          <span class="hijri">${s||"\u2014"}</span>
        </div>
        ${this._config?.show_clock===!1?d:_`<span class="clock">${this._time(e)}</span>`}
      </div>
    `}_renderEvents(t,e){if(!t)return d;let s=new Date(e.getFullYear(),e.getMonth(),e.getDate()),a=Object.entries(t.attributes).filter(([h,o])=>h.startsWith("event_")&&typeof o=="string"&&o).map(([h,o])=>({key:h.slice(6).replace(/-/g,"_"),date:new Date(`${o}T00:00:00`)})).filter(h=>!isNaN(h.date.getTime())&&h.date>=s).sort((h,o)=>h.date.getTime()-o.date.getTime()).slice(0,2);if(!a.length)return d;let n=new Date(s.getTime()+864e5),r=h=>h.getTime()===s.getTime()?this._t("today"):h.getTime()===n.getTime()?this._t("tomorrow"):h.toLocaleDateString(this._lang,{day:"numeric",month:"short",year:"numeric"});return _`
      <div class="events">
        <span class="section">${this._t("next_events")}</span>
        <div class="event-list">
          ${a.map(h=>_`
              <div class="event">
                <span class="event-name">${this._t(`event.${h.key}`)}</span>
                <span class="event-date">${r(h.date)}</span>
              </div>
            `)}
        </div>
      </div>
    `}_renderQibla(t){let e=parseFloat(t?.state??"");if(isNaN(e))return d;let s=(e-90)*Math.PI/180,a=Math.cos(s)*26,n=Math.sin(s)*26;return _`
      <div class="qibla">
        <svg viewBox="-35 -35 70 70" class="compass" aria-hidden="true">
          <circle r="33" fill="none" stroke="var(--divider-color)" stroke-width="1.5" />
          ${[["N",0,-25],["E",25,0],["S",0,25],["W",-25,0]].map(([r,h,o])=>mt`<text x=${h} y=${o} text-anchor="middle" dominant-baseline="central" class="point">${r}</text>`)}
          <line x1="0" y1="0" x2=${a} y2=${n} class="needle" />
          <circle cx=${a} cy=${n} r="4" class="needle-head" />
          <circle r="3" class="needle-head" />
        </svg>
        <div class="qibla-text">
          <span class="section">${this._t("qibla")}</span>
          <span class="degrees">${e.toFixed(1)}°</span>
          <span class="cardinal">${It(e)}</span>
        </div>
      </div>
    `}};S.properties={hass:{attribute:!1},_config:{state:!0}},S.styles=L`
    :host {
      display: block;
    }
    .card {
      padding: 12px;
    }
    .empty {
      padding: 16px;
      color: var(--secondary-text-color);
    }
    .prayers {
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 4px;
    }
    .prayer {
      display: flex;
      flex-direction: column;
      align-items: center;
      padding: 8px 4px;
      border-radius: var(--ha-card-border-radius, 12px);
      background: var(--secondary-background-color);
      border: 2px solid transparent;
    }
    .prayer.next {
      border-color: var(--primary-color);
    }
    .prayer.current {
      background: var(--primary-color);
    }
    .label {
      font-size: 0.75em;
      font-weight: 500;
      color: var(--secondary-text-color);
      text-transform: uppercase;
      letter-spacing: 0.5px;
    }
    .time {
      font-size: 1.1em;
      font-weight: 600;
      margin-top: 2px;
      color: var(--primary-text-color);
    }
    .prayer.current .label,
    .prayer.current .time {
      color: var(--text-primary-color, #fff);
    }
    .next-line {
      text-align: center;
      padding: 8px 0 0;
      color: var(--secondary-text-color);
    }
    .info,
    .events,
    .qibla {
      border-top: 1px solid var(--divider-color);
      margin-top: 8px;
      padding: 8px 4px 0;
    }
    .info {
      display: flex;
      justify-content: space-between;
      align-items: center;
    }
    .section {
      display: block;
      font-size: 0.7em;
      font-weight: 500;
      text-transform: uppercase;
      letter-spacing: 0.5px;
      color: var(--secondary-text-color);
      margin-bottom: 2px;
    }
    .hijri {
      font-weight: 600;
    }
    .clock {
      font-size: 1.6em;
      font-weight: 300;
    }
    .event-list {
      display: flex;
      gap: 12px;
    }
    .event {
      display: flex;
      flex-direction: column;
      flex: 1;
    }
    .event-name {
      font-size: 0.85em;
      font-weight: 600;
    }
    .event-date {
      font-size: 0.75em;
      color: var(--secondary-text-color);
    }
    .qibla {
      display: flex;
      align-items: center;
      gap: 12px;
    }
    .compass {
      width: 70px;
      height: 70px;
      flex-shrink: 0;
    }
    .point {
      font-size: 8px;
      font-weight: bold;
      fill: var(--secondary-text-color);
    }
    .needle {
      stroke: var(--error-color, #c62828);
      stroke-width: 3;
      stroke-linecap: round;
    }
    .needle-head {
      fill: var(--error-color, #c62828);
    }
    .qibla-text {
      display: flex;
      flex-direction: column;
    }
    .degrees {
      font-size: 1.3em;
      font-weight: 700;
    }
    .cardinal {
      color: var(--secondary-text-color);
    }
  `;function St(){let i=document.querySelector("home-assistant")?.hass;return i?.locale?.language??i?.language??navigator.language}customElements.get("muslim-calendar-card")||customElements.define("muslim-calendar-card",S);customElements.get("prayer-horizon-card")||customElements.define("prayer-horizon-card",class extends S{});window.customCards=window.customCards||[];window.customCards.some(i=>i.type==="muslim-calendar-card")||window.customCards.push({type:"muslim-calendar-card",name:"Muslim Calendar",get description(){return U(St(),"description")},preview:!0,documentationURL:"https://github.com/lunarok/muslim_calendar"});export{S as MuslimCalendarCard,At as deviceEntities};
