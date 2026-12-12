var V=globalThis,Z=V.ShadowRoot&&(V.ShadyCSS===void 0||V.ShadyCSS.nativeShadow)&&"adoptedStyleSheets"in Document.prototype&&"replace"in CSSStyleSheet.prototype,it=Symbol(),St=new WeakMap,I=class{constructor(t,e,a){if(this._$cssResult$=!0,a!==it)throw Error("CSSResult is not constructable. Use `unsafeCSS` or `css` instead.");this.cssText=t,this.t=e}get styleSheet(){let t=this.o,e=this.t;if(Z&&t===void 0){let a=e!==void 0&&e.length===1;a&&(t=St.get(e)),t===void 0&&((this.o=t=new CSSStyleSheet).replaceSync(this.cssText),a&&St.set(e,t))}return t}toString(){return this.cssText}},Tt=n=>new I(typeof n=="string"?n:n+"",void 0,it),nt=(n,...t)=>{let e=n.length===1?n[0]:t.reduce((a,i,s)=>a+(r=>{if(r._$cssResult$===!0)return r.cssText;if(typeof r=="number")return r;throw Error("Value passed to 'css' function must be a 'css' function result: "+r+". Use 'unsafeCSS' to pass non-literal values, but take care to ensure page security.")})(i)+n[s+1],n[0]);return new I(e,n,it)},Et=(n,t)=>{if(Z)n.adoptedStyleSheets=t.map(e=>e instanceof CSSStyleSheet?e:e.styleSheet);else for(let e of t){let a=document.createElement("style"),i=V.litNonce;i!==void 0&&a.setAttribute("nonce",i),a.textContent=e.cssText,n.appendChild(a)}},st=Z?n=>n:n=>n instanceof CSSStyleSheet?(t=>{let e="";for(let a of t.cssRules)e+=a.cssText;return Tt(e)})(n):n;var{is:ve,defineProperty:we,getOwnPropertyDescriptor:$e,getOwnPropertyNames:xe,getOwnPropertySymbols:ke,getPrototypeOf:je}=Object,Y=globalThis,Dt=Y.trustedTypes,Ae=Dt?Dt.emptyScript:"",Se=Y.reactiveElementPolyfillSupport,P=(n,t)=>n,rt={toAttribute(n,t){switch(t){case Boolean:n=n?Ae:null;break;case Object:case Array:n=n==null?n:JSON.stringify(n)}return n},fromAttribute(n,t){let e=n;switch(t){case Boolean:e=n!==null;break;case Number:e=n===null?null:Number(n);break;case Object:case Array:try{e=JSON.parse(n)}catch{e=null}}return e}},Rt=(n,t)=>!ve(n,t),Ct={attribute:!0,type:String,converter:rt,reflect:!1,useDefault:!1,hasChanged:Rt};Symbol.metadata??=Symbol("metadata"),Y.litPropertyMetadata??=new WeakMap;var $=class extends HTMLElement{static addInitializer(t){this._$Ei(),(this.l??=[]).push(t)}static get observedAttributes(){return this.finalize(),this._$Eh&&[...this._$Eh.keys()]}static createProperty(t,e=Ct){if(e.state&&(e.attribute=!1),this._$Ei(),this.prototype.hasOwnProperty(t)&&((e=Object.create(e)).wrapped=!0),this.elementProperties.set(t,e),!e.noAccessor){let a=Symbol(),i=this.getPropertyDescriptor(t,a,e);i!==void 0&&we(this.prototype,t,i)}}static getPropertyDescriptor(t,e,a){let{get:i,set:s}=$e(this.prototype,t)??{get(){return this[e]},set(r){this[e]=r}};return{get:i,set(r){let l=i?.call(this);s?.call(this,r),this.requestUpdate(t,l,a)},configurable:!0,enumerable:!0}}static getPropertyOptions(t){return this.elementProperties.get(t)??Ct}static _$Ei(){if(this.hasOwnProperty(P("elementProperties")))return;let t=je(this);t.finalize(),t.l!==void 0&&(this.l=[...t.l]),this.elementProperties=new Map(t.elementProperties)}static finalize(){if(this.hasOwnProperty(P("finalized")))return;if(this.finalized=!0,this._$Ei(),this.hasOwnProperty(P("properties"))){let e=this.properties,a=[...xe(e),...ke(e)];for(let i of a)this.createProperty(i,e[i])}let t=this[Symbol.metadata];if(t!==null){let e=litPropertyMetadata.get(t);if(e!==void 0)for(let[a,i]of e)this.elementProperties.set(a,i)}this._$Eh=new Map;for(let[e,a]of this.elementProperties){let i=this._$Eu(e,a);i!==void 0&&this._$Eh.set(i,e)}this.elementStyles=this.finalizeStyles(this.styles)}static finalizeStyles(t){let e=[];if(Array.isArray(t)){let a=new Set(t.flat(1/0).reverse());for(let i of a)e.unshift(st(i))}else t!==void 0&&e.push(st(t));return e}static _$Eu(t,e){let a=e.attribute;return a===!1?void 0:typeof a=="string"?a:typeof t=="string"?t.toLowerCase():void 0}constructor(){super(),this._$Ep=void 0,this.isUpdatePending=!1,this.hasUpdated=!1,this._$Em=null,this._$Ev()}_$Ev(){this._$ES=new Promise(t=>this.enableUpdating=t),this._$AL=new Map,this._$E_(),this.requestUpdate(),this.constructor.l?.forEach(t=>t(this))}addController(t){(this._$EO??=new Set).add(t),this.renderRoot!==void 0&&this.isConnected&&t.hostConnected?.()}removeController(t){this._$EO?.delete(t)}_$E_(){let t=new Map,e=this.constructor.elementProperties;for(let a of e.keys())this.hasOwnProperty(a)&&(t.set(a,this[a]),delete this[a]);t.size>0&&(this._$Ep=t)}createRenderRoot(){let t=this.shadowRoot??this.attachShadow(this.constructor.shadowRootOptions);return Et(t,this.constructor.elementStyles),t}connectedCallback(){this.renderRoot??=this.createRenderRoot(),this.enableUpdating(!0),this._$EO?.forEach(t=>t.hostConnected?.())}enableUpdating(t){}disconnectedCallback(){this._$EO?.forEach(t=>t.hostDisconnected?.())}attributeChangedCallback(t,e,a){this._$AK(t,a)}_$ET(t,e){let a=this.constructor.elementProperties.get(t),i=this.constructor._$Eu(t,a);if(i!==void 0&&a.reflect===!0){let s=(a.converter?.toAttribute!==void 0?a.converter:rt).toAttribute(e,a.type);this._$Em=t,s==null?this.removeAttribute(i):this.setAttribute(i,s),this._$Em=null}}_$AK(t,e){let a=this.constructor,i=a._$Eh.get(t);if(i!==void 0&&this._$Em!==i){let s=a.getPropertyOptions(i),r=typeof s.converter=="function"?{fromAttribute:s.converter}:s.converter?.fromAttribute!==void 0?s.converter:rt;this._$Em=i;let l=r.fromAttribute(e,s.type);this[i]=l??this._$Ej?.get(i)??l,this._$Em=null}}requestUpdate(t,e,a,i=!1,s){if(t!==void 0){let r=this.constructor;if(i===!1&&(s=this[t]),a??=r.getPropertyOptions(t),!((a.hasChanged??Rt)(s,e)||a.useDefault&&a.reflect&&s===this._$Ej?.get(t)&&!this.hasAttribute(r._$Eu(t,a))))return;this.C(t,e,a)}this.isUpdatePending===!1&&(this._$ES=this._$EP())}C(t,e,{useDefault:a,reflect:i,wrapped:s},r){a&&!(this._$Ej??=new Map).has(t)&&(this._$Ej.set(t,r??e??this[t]),s!==!0||r!==void 0)||(this._$AL.has(t)||(this.hasUpdated||a||(e=void 0),this._$AL.set(t,e)),i===!0&&this._$Em!==t&&(this._$Eq??=new Set).add(t))}async _$EP(){this.isUpdatePending=!0;try{await this._$ES}catch(e){Promise.reject(e)}let t=this.scheduleUpdate();return t!=null&&await t,!this.isUpdatePending}scheduleUpdate(){return this.performUpdate()}performUpdate(){if(!this.isUpdatePending)return;if(!this.hasUpdated){if(this.renderRoot??=this.createRenderRoot(),this._$Ep){for(let[i,s]of this._$Ep)this[i]=s;this._$Ep=void 0}let a=this.constructor.elementProperties;if(a.size>0)for(let[i,s]of a){let{wrapped:r}=s,l=this[i];r!==!0||this._$AL.has(i)||l===void 0||this.C(i,void 0,s,l)}}let t=!1,e=this._$AL;try{t=this.shouldUpdate(e),t?(this.willUpdate(e),this._$EO?.forEach(a=>a.hostUpdate?.()),this.update(e)):this._$EM()}catch(a){throw t=!1,this._$EM(),a}t&&this._$AE(e)}willUpdate(t){}_$AE(t){this._$EO?.forEach(e=>e.hostUpdated?.()),this.hasUpdated||(this.hasUpdated=!0,this.firstUpdated(t)),this.updated(t)}_$EM(){this._$AL=new Map,this.isUpdatePending=!1}get updateComplete(){return this.getUpdateComplete()}getUpdateComplete(){return this._$ES}shouldUpdate(t){return!0}update(t){this._$Eq&&=this._$Eq.forEach(e=>this._$ET(e,this[e])),this._$EM()}updated(t){}firstUpdated(t){}};$.elementStyles=[],$.shadowRootOptions={mode:"open"},$[P("elementProperties")]=new Map,$[P("finalized")]=new Map,Se?.({ReactiveElement:$}),(Y.reactiveElementVersions??=[]).push("2.1.2");var ct=globalThis,Mt=n=>n,Q=ct.trustedTypes,qt=Q?Q.createPolicy("lit-html",{createHTML:n=>n}):void 0,Ot="$lit$",x=`lit$${Math.random().toFixed(9).slice(2)}$`,Lt="?"+x,Te=`<${Lt}>`,E=document,L=()=>E.createComment(""),F=n=>n===null||typeof n!="object"&&typeof n!="function",pt=Array.isArray,Ee=n=>pt(n)||typeof n?.[Symbol.iterator]=="function",ot=`[ 	
\f\r]`,O=/<(?:(!--|\/[^a-zA-Z])|(\/?[a-zA-Z][^>\s]*)|(\/?$))/g,zt=/-->/g,Ht=/>/g,S=RegExp(`>|${ot}(?:([^\\s"'>=/]+)(${ot}*=${ot}*(?:[^ 	
\f\r"'\`<>=]|("|')|))|$)`,"g"),Nt=/'/g,It=/"/g,Ft=/^(?:script|style|textarea|title)$/i,ft=n=>(t,...e)=>({_$litType$:n,strings:t,values:e}),u=ft(1),Ut=ft(2),Ie=ft(3),D=Symbol.for("lit-noChange"),m=Symbol.for("lit-nothing"),Pt=new WeakMap,T=E.createTreeWalker(E,129);function Jt(n,t){if(!pt(n)||!n.hasOwnProperty("raw"))throw Error("invalid template strings array");return qt!==void 0?qt.createHTML(t):t}var De=(n,t)=>{let e=n.length-1,a=[],i,s=t===2?"<svg>":t===3?"<math>":"",r=O;for(let l=0;l<e;l++){let d=n[l],o,c,f=-1,h=0;for(;h<d.length&&(r.lastIndex=h,c=r.exec(d),c!==null);)h=r.lastIndex,r===O?c[1]==="!--"?r=zt:c[1]!==void 0?r=Ht:c[2]!==void 0?(Ft.test(c[2])&&(i=RegExp("</"+c[2],"g")),r=S):c[3]!==void 0&&(r=S):r===S?c[0]===">"?(r=i??O,f=-1):c[1]===void 0?f=-2:(f=r.lastIndex-c[2].length,o=c[1],r=c[3]===void 0?S:c[3]==='"'?It:Nt):r===It||r===Nt?r=S:r===zt||r===Ht?r=O:(r=S,i=void 0);let p=r===S&&n[l+1].startsWith("/>")?" ":"";s+=r===O?d+Te:f>=0?(a.push(o),d.slice(0,f)+Ot+d.slice(f)+x+p):d+x+(f===-2?l:p)}return[Jt(n,s+(n[e]||"<?>")+(t===2?"</svg>":t===3?"</math>":"")),a]},U=class n{constructor({strings:t,_$litType$:e},a){let i;this.parts=[];let s=0,r=0,l=t.length-1,d=this.parts,[o,c]=De(t,e);if(this.el=n.createElement(o,a),T.currentNode=this.el.content,e===2||e===3){let f=this.el.content.firstChild;f.replaceWith(...f.childNodes)}for(;(i=T.nextNode())!==null&&d.length<l;){if(i.nodeType===1){if(i.hasAttributes())for(let f of i.getAttributeNames())if(f.endsWith(Ot)){let h=c[r++],p=i.getAttribute(f).split(x),_=/([.?@])?(.*)/.exec(h);d.push({type:1,index:s,name:_[2],strings:p,ctor:_[1]==="."?ht:_[1]==="?"?lt:_[1]==="@"?mt:q}),i.removeAttribute(f)}else f.startsWith(x)&&(d.push({type:6,index:s}),i.removeAttribute(f));if(Ft.test(i.tagName)){let f=i.textContent.split(x),h=f.length-1;if(h>0){i.textContent=Q?Q.emptyScript:"";for(let p=0;p<h;p++)i.append(f[p],L()),T.nextNode(),d.push({type:2,index:++s});i.append(f[h],L())}}}else if(i.nodeType===8)if(i.data===Lt)d.push({type:2,index:s});else{let f=-1;for(;(f=i.data.indexOf(x,f+1))!==-1;)d.push({type:7,index:s}),f+=x.length-1}s++}}static createElement(t,e){let a=E.createElement("template");return a.innerHTML=t,a}};function M(n,t,e=n,a){if(t===D)return t;let i=a!==void 0?e._$Co?.[a]:e._$Cl,s=F(t)?void 0:t._$litDirective$;return i?.constructor!==s&&(i?._$AO?.(!1),s===void 0?i=void 0:(i=new s(n),i._$AT(n,e,a)),a!==void 0?(e._$Co??=[])[a]=i:e._$Cl=i),i!==void 0&&(t=M(n,i._$AS(n,t.values),i,a)),t}var dt=class{constructor(t,e){this._$AV=[],this._$AN=void 0,this._$AD=t,this._$AM=e}get parentNode(){return this._$AM.parentNode}get _$AU(){return this._$AM._$AU}u(t){let{el:{content:e},parts:a}=this._$AD,i=(t?.creationScope??E).importNode(e,!0);T.currentNode=i;let s=T.nextNode(),r=0,l=0,d=a[0];for(;d!==void 0;){if(r===d.index){let o;d.type===2?o=new J(s,s.nextSibling,this,t):d.type===1?o=new d.ctor(s,d.name,d.strings,this,t):d.type===6&&(o=new ut(s,this,t)),this._$AV.push(o),d=a[++l]}r!==d?.index&&(s=T.nextNode(),r++)}return T.currentNode=E,i}p(t){let e=0;for(let a of this._$AV)a!==void 0&&(a.strings!==void 0?(a._$AI(t,a,e),e+=a.strings.length-2):a._$AI(t[e])),e++}},J=class n{get _$AU(){return this._$AM?._$AU??this._$Cv}constructor(t,e,a,i){this.type=2,this._$AH=m,this._$AN=void 0,this._$AA=t,this._$AB=e,this._$AM=a,this.options=i,this._$Cv=i?.isConnected??!0}get parentNode(){let t=this._$AA.parentNode,e=this._$AM;return e!==void 0&&t?.nodeType===11&&(t=e.parentNode),t}get startNode(){return this._$AA}get endNode(){return this._$AB}_$AI(t,e=this){t=M(this,t,e),F(t)?t===m||t==null||t===""?(this._$AH!==m&&this._$AR(),this._$AH=m):t!==this._$AH&&t!==D&&this._(t):t._$litType$!==void 0?this.$(t):t.nodeType!==void 0?this.T(t):Ee(t)?this.k(t):this._(t)}O(t){return this._$AA.parentNode.insertBefore(t,this._$AB)}T(t){this._$AH!==t&&(this._$AR(),this._$AH=this.O(t))}_(t){this._$AH!==m&&F(this._$AH)?this._$AA.nextSibling.data=t:this.T(E.createTextNode(t)),this._$AH=t}$(t){let{values:e,_$litType$:a}=t,i=typeof a=="number"?this._$AC(t):(a.el===void 0&&(a.el=U.createElement(Jt(a.h,a.h[0]),this.options)),a);if(this._$AH?._$AD===i)this._$AH.p(e);else{let s=new dt(i,this),r=s.u(this.options);s.p(e),this.T(r),this._$AH=s}}_$AC(t){let e=Pt.get(t.strings);return e===void 0&&Pt.set(t.strings,e=new U(t)),e}k(t){pt(this._$AH)||(this._$AH=[],this._$AR());let e=this._$AH,a,i=0;for(let s of t)i===e.length?e.push(a=new n(this.O(L()),this.O(L()),this,this.options)):a=e[i],a._$AI(s),i++;i<e.length&&(this._$AR(a&&a._$AB.nextSibling,i),e.length=i)}_$AR(t=this._$AA.nextSibling,e){for(this._$AP?.(!1,!0,e);t!==this._$AB;){let a=Mt(t).nextSibling;Mt(t).remove(),t=a}}setConnected(t){this._$AM===void 0&&(this._$Cv=t,this._$AP?.(t))}},q=class{get tagName(){return this.element.tagName}get _$AU(){return this._$AM._$AU}constructor(t,e,a,i,s){this.type=1,this._$AH=m,this._$AN=void 0,this.element=t,this.name=e,this._$AM=i,this.options=s,a.length>2||a[0]!==""||a[1]!==""?(this._$AH=Array(a.length-1).fill(new String),this.strings=a):this._$AH=m}_$AI(t,e=this,a,i){let s=this.strings,r=!1;if(s===void 0)t=M(this,t,e,0),r=!F(t)||t!==this._$AH&&t!==D,r&&(this._$AH=t);else{let l=t,d,o;for(t=s[0],d=0;d<s.length-1;d++)o=M(this,l[a+d],e,d),o===D&&(o=this._$AH[d]),r||=!F(o)||o!==this._$AH[d],o===m?t=m:t!==m&&(t+=(o??"")+s[d+1]),this._$AH[d]=o}r&&!i&&this.j(t)}j(t){t===m?this.element.removeAttribute(this.name):this.element.setAttribute(this.name,t??"")}},ht=class extends q{constructor(){super(...arguments),this.type=3}j(t){this.element[this.name]=t===m?void 0:t}},lt=class extends q{constructor(){super(...arguments),this.type=4}j(t){this.element.toggleAttribute(this.name,!!t&&t!==m)}},mt=class extends q{constructor(t,e,a,i,s){super(t,e,a,i,s),this.type=5}_$AI(t,e=this){if((t=M(this,t,e,0)??m)===D)return;let a=this._$AH,i=t===m&&a!==m||t.capture!==a.capture||t.once!==a.once||t.passive!==a.passive,s=t!==m&&(a===m||i);i&&this.element.removeEventListener(this.name,this,a),s&&this.element.addEventListener(this.name,this,t),this._$AH=t}handleEvent(t){typeof this._$AH=="function"?this._$AH.call(this.options?.host??this.element,t):this._$AH.handleEvent(t)}},ut=class{constructor(t,e,a){this.element=t,this.type=6,this._$AN=void 0,this._$AM=e,this.options=a}get _$AU(){return this._$AM._$AU}_$AI(t){M(this,t)}};var Ce=ct.litHtmlPolyfillSupport;Ce?.(U,J),(ct.litHtmlVersions??=[]).push("3.3.3");var Bt=(n,t,e)=>{let a=e?.renderBefore??t,i=a._$litPart$;if(i===void 0){let s=e?.renderBefore??null;a._$litPart$=i=new J(t.insertBefore(L(),s),s,void 0,e??{})}return i._$AI(n),i};var _t=globalThis,k=class extends ${constructor(){super(...arguments),this.renderOptions={host:this},this._$Do=void 0}createRenderRoot(){let t=super.createRenderRoot();return this.renderOptions.renderBefore??=t.firstChild,t}update(t){let e=this.render();this.hasUpdated||(this.renderOptions.isConnected=this.isConnected),super.update(t),this._$Do=Bt(e,this.renderRoot,this.renderOptions)}connectedCallback(){super.connectedCallback(),this._$Do?.setConnected(!0)}disconnectedCallback(){super.disconnectedCallback(),this._$Do?.setConnected(!1)}render(){return D}};k._$litElement$=!0,k.finalized=!0,_t.litElementHydrateSupport?.({LitElement:k});var Re=_t.litElementPolyfillSupport;Re?.({LitElement:k});(_t.litElementVersions??=[]).push("4.2.2");var Wt={description:"Prayer times, Hijri date, next Islamic events and Qibla compass.",fajr:"Fajr",shuruq:"Sunrise",dhuhr:"Dhuhr",asr:"Asr",maghrib:"Maghrib",isha:"Isha",hijri_date:"Hijri date",next_events:"Next events",qibla:"Qibla",next_prayer:"{prayer} in {time}",minutes:"{m} min",hours:"{h} h {m}",today:"Today",tomorrow:"Tomorrow",not_found:"No Muslim Calendar device found. Add the integration first.",device:"Location (default: the first one)",show_clock:"Show the clock",show_events:"Show the next events",show_qibla:"Show the Qibla compass",jumua:"Jumu'a",imsak:"Imsak",tahajjud:"Tahajjud",iftar:"Iftar",iqamah_short:"Iqamah",makruh_now:"Makruh time ({name}) until {time}","makruh.tulu":"sunrise","makruh.istiwa":"zenith","makruh.ghurub":"sunset",timeline:"Timeline of the day",makruh_legend:"Makruh times (no voluntary prayer)",ramadan_day:"Ramadan, day {day}",suhur_iftar:"Suhur and iftar",iftar_in:"Iftar in {time}",imsak_in:"Imsak in {time}",fast_forbidden:"Fasting forbidden today: {reason}",fast_disliked:"Fasting disliked today: {reason}",fast_recommended:"Recommended fast today: {reason}",fast_tomorrow:"Tomorrow, recommended fast: {reason}","fast.monday":"Monday","fast.thursday":"Thursday","fast.white_days":"white days","fast.tasua":"Tasu'a","fast.ashura":"Ashura","fast.dhu_al_hijjah":"first days of Dhu al-Hijjah","fast.arafat":"day of Arafat","fast.six_shawwal":"six days of Shawwal","fast.eid_al_fitr":"Eid al-Fitr","fast.eid_al_adha":"Eid al-Adha","fast.tashriq":"days of Tashriq","fast.day_of_doubt":"day of doubt","fast.friday_alone":"Friday fasted alone","fast.saturday_alone":"Saturday fasted alone",show_month:"Timetable of the month",show_day:"Back to the day",previous_month:"Previous month",next_month:"Next month",print:"Print",loading:"Loading\u2026",month_error:"The times of the month could not be loaded",hijri_short:"Hijri",timetable:"Prayer times",print_jumua_note:"On Fridays, the Dhuhr column gives the time of Jumu'a.",print_iqamah_note:"Under each time: the iqamah.",view:"View",size:"Size",times:"Times shown",show_iqamah:"Show the iqamah",show_jumua:"Jumu'a instead of Dhuhr on Fridays",show_location:"Show the name of the location",show_timeline:"Show the timeline of the day",show_makruh:"Show the makruh times",show_fasting:"Show the fasting of the day",ramadan_mode:"Ramadan section",events_count:"Number of events","section.times":"Times","section.display":"Sections","section.ramadan":"Ramadan and fasting","view.day":"Day","view.month":"Month (printable timetable)",show_ramadan:"Timetable of Ramadan",ramadan_unknown:"The date of the next Ramadan is not known yet.","view.ramadan":"Ramadan (printable timetable)","size.compact":"Compact","size.normal":"Normal","size.large":"Large (tablet)","ramadan_mode.auto":"During Ramadan","ramadan_mode.on":"Always","ramadan_mode.off":"Never","help.ramadan_mode":"Countdown to the iftar or the imsak, day of Ramadan and sacred night. Always: also for the fasts outside Ramadan.","help.show_fasting":"Outside Ramadan: recommended fast today or tomorrow, or a day when fasting is forbidden.","help.times":"Imsak and tahajjud are moments: they are never highlighted as the current prayer.",ah:"AH","month.1":"Muharram","month.2":"Safar","month.3":"Rabi al-Awwal","month.4":"Rabi al-Akhir","month.5":"Jumada al-Awwal","month.6":"Jumada al-Akhir","month.7":"Rajab","month.8":"Sha'ban","month.9":"Ramadan","month.10":"Shawwal","month.11":"Dhu al-Qa'dah","month.12":"Dhu al-Hijjah","event.islamic_new_year":"Islamic New Year","event.ashura":"Ashura","event.mawlid_al_nabi":"Mawlid al-Nabi","event.al_isra_wal_miraj":"Al-Isra wal-Miraj","event.laylat_al_barahah":"Laylat al-Bara'ah","event.first_day_of_ramadan":"First day of Ramadan","event.last_10_nights_of_ramadan":"Last 10 nights of Ramadan","event.laylat_al_qadr":"Laylat al-Qadr","event.eid_al_fitr":"Eid al-Fitr","event.10_most_blessed_days":"First 10 days of Dhu al-Hijjah","event.day_of_arafat":"Day of Arafat","event.eid_al_adha":"Eid al-Adha","event.tasua":"Tasu'a","event.day_of_tarwiyah":"Day of Tarwiyah","event.days_of_tashriq":"Days of Tashriq","event.white_days":"White days","event.monday_fast":"Monday fast","event.thursday_fast":"Thursday fast","event.six_days_of_shawwal":"Six days of Shawwal","event.odd_night":"Odd night"},Kt={en:Wt,fr:{description:"Heures de pri\xE8re, date h\xE9girienne, prochains \xE9v\xE9nements islamiques et boussole de la qibla.",fajr:"Fajr",shuruq:"Chourouq",dhuhr:"Dhuhr",asr:"Asr",maghrib:"Maghrib",isha:"Isha",hijri_date:"Date h\xE9girienne",next_events:"Prochains \xE9v\xE9nements",qibla:"Qibla",next_prayer:"{prayer} dans {time}",minutes:"{m} min",hours:"{h} h {m}",today:"Aujourd'hui",tomorrow:"Demain",not_found:"Aucun appareil Muslim Calendar trouv\xE9. Ajoutez d'abord l'int\xE9gration.",device:"Lieu (par d\xE9faut : le premier)",show_clock:"Afficher l'horloge",show_events:"Afficher les prochains \xE9v\xE9nements",show_qibla:"Afficher la boussole de la qibla",jumua:"Jumu'a",imsak:"Imsak",tahajjud:"Tahajjud",iftar:"Iftar",iqamah_short:"Iqama",makruh_now:"Moment makrouh ({name}) jusqu'\xE0 {time}","makruh.tulu":"lever du soleil","makruh.istiwa":"z\xE9nith","makruh.ghurub":"coucher du soleil",timeline:"Frise de la journ\xE9e",makruh_legend:"Moments makrouh (pas de pri\xE8re sur\xE9rogatoire)",ramadan_day:"Ramadan, jour {day}",suhur_iftar:"Suhur et iftar",iftar_in:"Iftar dans {time}",imsak_in:"Imsak dans {time}",fast_forbidden:"Je\xFBne interdit aujourd'hui : {reason}",fast_disliked:"Je\xFBne d\xE9conseill\xE9 aujourd'hui : {reason}",fast_recommended:"Je\xFBne recommand\xE9 aujourd'hui : {reason}",fast_tomorrow:"Demain, je\xFBne recommand\xE9 : {reason}","fast.monday":"lundi","fast.thursday":"jeudi","fast.white_days":"jours blancs","fast.tasua":"Tasu'a","fast.ashura":"Achoura","fast.dhu_al_hijjah":"premiers jours de Dhou al-Hijja","fast.arafat":"jour d'Arafat","fast.six_shawwal":"six jours de Chawwal","fast.eid_al_fitr":"A\xEFd al-Fitr","fast.eid_al_adha":"A\xEFd al-Adha","fast.tashriq":"jours de Tachriq","fast.day_of_doubt":"jour du doute","fast.friday_alone":"vendredi je\xFBn\xE9 seul","fast.saturday_alone":"samedi je\xFBn\xE9 seul",show_month:"Horaires du mois",show_day:"Retour \xE0 la journ\xE9e",previous_month:"Mois pr\xE9c\xE9dent",next_month:"Mois suivant",print:"Imprimer",loading:"Chargement\u2026",month_error:"Impossible de charger les horaires du mois",hijri_short:"H\xE9gire",timetable:"Horaires de pri\xE8re",print_jumua_note:"Le vendredi, la colonne Dhuhr donne l'heure du Jumu'a.",print_iqamah_note:"Sous chaque heure : l'iqama.",view:"Vue",size:"Taille",times:"Horaires affich\xE9s",show_iqamah:"Afficher l'iqama",show_jumua:"Jumu'a \xE0 la place de Dhuhr le vendredi",show_location:"Afficher le nom du lieu",show_timeline:"Afficher la frise de la journ\xE9e",show_makruh:"Afficher les moments makrouh",show_fasting:"Afficher le je\xFBne du jour",ramadan_mode:"Encadr\xE9 Ramadan",events_count:"Nombre d'\xE9v\xE9nements","section.times":"Horaires","section.display":"Sections","section.ramadan":"Ramadan et je\xFBne","view.day":"Journ\xE9e","view.month":"Mois (tableau imprimable)",show_ramadan:"Horaires du Ramadan",ramadan_unknown:"La date du prochain Ramadan n'est pas encore connue.","view.ramadan":"Ramadan (tableau imprimable)","size.compact":"Compacte","size.normal":"Normale","size.large":"Grande (tablette)","ramadan_mode.auto":"Pendant le Ramadan","ramadan_mode.on":"Toujours","ramadan_mode.off":"Jamais","help.ramadan_mode":"Compte \xE0 rebours de l'iftar ou de l'imsak, jour du Ramadan et nuit sacr\xE9e. Toujours : aussi pour les je\xFBnes hors Ramadan.","help.show_fasting":"Hors Ramadan : je\xFBne recommand\xE9 aujourd'hui ou demain, ou jour o\xF9 le je\xFBne est interdit.","help.times":"L'imsak et le tahajjud sont des moments : ils ne sont jamais surlign\xE9s comme pri\xE8re en cours.",ah:"H","month.1":"Mouharram","month.2":"Safar","month.3":"Rabi al-Awwal","month.4":"Rabi al-Akhir","month.5":"Joumada al-Oula","month.6":"Joumada al-Akhira","month.7":"Rajab","month.8":"Chaabane","month.9":"Ramadan","month.10":"Chawwal","month.11":"Dhou al-Qi'da","month.12":"Dhou al-Hijja","event.islamic_new_year":"Nouvel an h\xE9girien","event.ashura":"Achoura","event.mawlid_al_nabi":"Mawlid","event.al_isra_wal_miraj":"Isra et Mi'raj","event.laylat_al_barahah":"Nuit du milieu de Chaabane","event.first_day_of_ramadan":"D\xE9but du Ramadan","event.last_10_nights_of_ramadan":"Dix derni\xE8res nuits du Ramadan","event.laylat_al_qadr":"Laylat al-Qadr","event.eid_al_fitr":"A\xEFd al-Fitr","event.10_most_blessed_days":"Dix premiers jours de Dhou al-Hijja","event.day_of_arafat":"Jour d'Arafat","event.eid_al_adha":"A\xEFd al-Adha","event.tasua":"Tasu'a","event.day_of_tarwiyah":"Jour de Tarwiya","event.days_of_tashriq":"Jours de Tachriq","event.white_days":"Jours blancs","event.monday_fast":"Je\xFBne du lundi","event.thursday_fast":"Je\xFBne du jeudi","event.six_days_of_shawwal":"Six jours de Chawwal","event.odd_night":"Nuit impaire"},id:{description:"Jadwal salat, tanggal Hijriah, hari besar Islam berikutnya, dan kompas kiblat.",fajr:"Subuh",shuruq:"Terbit",dhuhr:"Zuhur",asr:"Asar",maghrib:"Magrib",isha:"Isya",hijri_date:"Tanggal Hijriah",next_events:"Hari besar berikutnya",qibla:"Kiblat",next_prayer:"{prayer} dalam {time}",minutes:"{m} menit",hours:"{h} jam {m} menit",today:"Hari ini",tomorrow:"Besok",not_found:"Perangkat Muslim Calendar tidak ditemukan. Tambahkan integrasinya terlebih dahulu.",device:"Lokasi (bawaan: yang pertama)",show_clock:"Tampilkan jam",show_events:"Tampilkan hari besar berikutnya",show_qibla:"Tampilkan kompas kiblat",jumua:"Jumat",imsak:"Imsak",tahajjud:"Tahajud",iftar:"Berbuka",iqamah_short:"Ikamah",makruh_now:"Waktu makruh ({name}) sampai {time}","makruh.tulu":"matahari terbit","makruh.istiwa":"istiwa","makruh.ghurub":"matahari terbenam",timeline:"Garis waktu hari ini",makruh_legend:"Waktu makruh (tanpa salat sunah)",ramadan_day:"Ramadan, hari ke-{day}",suhur_iftar:"Sahur dan berbuka",iftar_in:"Berbuka dalam {time}",imsak_in:"Imsak dalam {time}",fast_forbidden:"Hari ini haram berpuasa: {reason}",fast_disliked:"Hari ini makruh berpuasa: {reason}",fast_recommended:"Puasa sunah hari ini: {reason}",fast_tomorrow:"Besok, puasa sunah: {reason}","fast.monday":"Senin","fast.thursday":"Kamis","fast.white_days":"Ayyamul Bidh","fast.tasua":"Tasua","fast.ashura":"Asyura","fast.dhu_al_hijjah":"awal Zulhijah","fast.arafat":"hari Arafah","fast.six_shawwal":"puasa Syawal","fast.eid_al_fitr":"Idulfitri","fast.eid_al_adha":"Iduladha","fast.tashriq":"hari Tasyrik","fast.day_of_doubt":"hari syak","fast.friday_alone":"Jumat saja","fast.saturday_alone":"Sabtu saja",show_month:"Jadwal bulan ini",show_day:"Kembali ke hari ini",previous_month:"Bulan sebelumnya",next_month:"Bulan berikutnya",print:"Cetak",loading:"Memuat\u2026",month_error:"Jadwal bulan ini tidak dapat dimuat",hijri_short:"Hijriah",timetable:"Jadwal salat",print_jumua_note:"Pada hari Jumat, kolom Zuhur berisi waktu salat Jumat.",print_iqamah_note:"Di bawah setiap waktu: ikamah.",view:"Tampilan",size:"Ukuran",times:"Waktu yang ditampilkan",show_iqamah:"Tampilkan ikamah",show_jumua:"Jumat menggantikan Zuhur pada hari Jumat",show_location:"Tampilkan nama lokasi",show_timeline:"Tampilkan garis waktu hari ini",show_makruh:"Tampilkan waktu makruh",show_fasting:"Tampilkan puasa hari ini",ramadan_mode:"Bagian Ramadan",events_count:"Jumlah hari besar","section.times":"Waktu","section.display":"Bagian","section.ramadan":"Ramadan dan puasa","view.day":"Hari","view.month":"Bulan (jadwal yang dapat dicetak)",show_ramadan:"Jadwal Ramadan",ramadan_unknown:"Tanggal Ramadan berikutnya belum diketahui.","view.ramadan":"Ramadan (jadwal yang dapat dicetak)","size.compact":"Ringkas","size.normal":"Normal","size.large":"Besar (tablet)","ramadan_mode.auto":"Selama Ramadan","ramadan_mode.on":"Selalu","ramadan_mode.off":"Tidak pernah","help.ramadan_mode":"Hitung mundur berbuka atau imsak, hari Ramadan dan malam mulia. Selalu: juga untuk puasa di luar Ramadan.","help.show_fasting":"Di luar Ramadan: puasa sunah hari ini atau besok, atau hari yang haram berpuasa.","help.times":"Imsak dan tahajud adalah waktu tertentu: tidak pernah disorot sebagai salat saat ini.",ah:"H","month.1":"Muharram","month.2":"Safar","month.3":"Rabiulawal","month.4":"Rabiulakhir","month.5":"Jumadilawal","month.6":"Jumadilakhir","month.7":"Rajab","month.8":"Syakban","month.9":"Ramadan","month.10":"Syawal","month.11":"Zulkaidah","month.12":"Zulhijah","event.islamic_new_year":"Tahun Baru Islam","event.ashura":"Asyura","event.mawlid_al_nabi":"Maulid Nabi","event.al_isra_wal_miraj":"Isra Mikraj","event.laylat_al_barahah":"Nisfu Syakban","event.first_day_of_ramadan":"Awal Ramadan","event.last_10_nights_of_ramadan":"Sepuluh malam terakhir Ramadan","event.laylat_al_qadr":"Lailatulqadar","event.eid_al_fitr":"Idulfitri","event.10_most_blessed_days":"Sepuluh hari pertama Zulhijah","event.day_of_arafat":"Hari Arafah","event.eid_al_adha":"Iduladha","event.tasua":"Tasua","event.day_of_tarwiyah":"Hari Tarwiyah","event.days_of_tashriq":"Hari Tasyrik","event.white_days":"Ayyamul Bidh","event.monday_fast":"Puasa Senin","event.thursday_fast":"Puasa Kamis","event.six_days_of_shawwal":"Puasa Syawal","event.odd_night":"Malam ganjil"},ar:{description:"\u0645\u0648\u0627\u0642\u064A\u062A \u0627\u0644\u0635\u0644\u0627\u0629 \u0648\u0627\u0644\u062A\u0627\u0631\u064A\u062E \u0627\u0644\u0647\u062C\u0631\u064A \u0648\u0627\u0644\u0645\u0646\u0627\u0633\u0628\u0627\u062A \u0627\u0644\u0625\u0633\u0644\u0627\u0645\u064A\u0629 \u0627\u0644\u0642\u0627\u062F\u0645\u0629 \u0648\u0628\u0648\u0635\u0644\u0629 \u0627\u0644\u0642\u0628\u0644\u0629.",fajr:"\u0627\u0644\u0641\u062C\u0631",shuruq:"\u0627\u0644\u0634\u0631\u0648\u0642",dhuhr:"\u0627\u0644\u0638\u0647\u0631",asr:"\u0627\u0644\u0639\u0635\u0631",maghrib:"\u0627\u0644\u0645\u063A\u0631\u0628",isha:"\u0627\u0644\u0639\u0634\u0627\u0621",hijri_date:"\u0627\u0644\u062A\u0627\u0631\u064A\u062E \u0627\u0644\u0647\u062C\u0631\u064A",next_events:"\u0627\u0644\u0645\u0646\u0627\u0633\u0628\u0627\u062A \u0627\u0644\u0642\u0627\u062F\u0645\u0629",qibla:"\u0627\u0644\u0642\u0628\u0644\u0629",next_prayer:"{prayer} \u0628\u0639\u062F {time}",minutes:"{m} \u062F\u0642\u064A\u0642\u0629",hours:"{h} \u0633 {m} \u062F",today:"\u0627\u0644\u064A\u0648\u0645",tomorrow:"\u063A\u062F\u0627\u064B",not_found:"\u0644\u0645 \u064A\u064F\u0639\u062B\u0631 \u0639\u0644\u0649 \u062C\u0647\u0627\u0632 \u0627\u0644\u062A\u0642\u0648\u064A\u0645 \u0627\u0644\u0625\u0633\u0644\u0627\u0645\u064A. \u0623\u0636\u0641 \u0627\u0644\u062A\u0643\u0627\u0645\u0644 \u0623\u0648\u0644\u0627\u064B.",device:"\u0627\u0644\u0645\u0648\u0642\u0639 (\u0627\u0641\u062A\u0631\u0627\u0636\u064A\u0627\u064B: \u0627\u0644\u0623\u0648\u0644)",show_clock:"\u0625\u0638\u0647\u0627\u0631 \u0627\u0644\u0633\u0627\u0639\u0629",show_events:"\u0625\u0638\u0647\u0627\u0631 \u0627\u0644\u0645\u0646\u0627\u0633\u0628\u0627\u062A \u0627\u0644\u0642\u0627\u062F\u0645\u0629",show_qibla:"\u0625\u0638\u0647\u0627\u0631 \u0628\u0648\u0635\u0644\u0629 \u0627\u0644\u0642\u0628\u0644\u0629",jumua:"\u0627\u0644\u062C\u0645\u0639\u0629",imsak:"\u0627\u0644\u0625\u0645\u0633\u0627\u0643",tahajjud:"\u0627\u0644\u062A\u0647\u062C\u062F",iftar:"\u0627\u0644\u0625\u0641\u0637\u0627\u0631",iqamah_short:"\u0627\u0644\u0625\u0642\u0627\u0645\u0629",makruh_now:"\u0648\u0642\u062A \u0643\u0631\u0627\u0647\u0629 ({name}) \u062D\u062A\u0649 {time}","makruh.tulu":"\u0627\u0644\u0634\u0631\u0648\u0642","makruh.istiwa":"\u0627\u0644\u0627\u0633\u062A\u0648\u0627\u0621","makruh.ghurub":"\u0627\u0644\u063A\u0631\u0648\u0628",timeline:"\u0634\u0631\u064A\u0637 \u0627\u0644\u064A\u0648\u0645",makruh_legend:"\u0623\u0648\u0642\u0627\u062A \u0627\u0644\u0643\u0631\u0627\u0647\u0629 (\u0644\u0627 \u0646\u0627\u0641\u0644\u0629)",ramadan_day:"\u0631\u0645\u0636\u0627\u0646\u060C \u0627\u0644\u064A\u0648\u0645 {day}",suhur_iftar:"\u0627\u0644\u0633\u062D\u0648\u0631 \u0648\u0627\u0644\u0625\u0641\u0637\u0627\u0631",iftar_in:"\u0627\u0644\u0625\u0641\u0637\u0627\u0631 \u0628\u0639\u062F {time}",imsak_in:"\u0627\u0644\u0625\u0645\u0633\u0627\u0643 \u0628\u0639\u062F {time}",fast_forbidden:"\u064A\u062D\u0631\u0645 \u0627\u0644\u0635\u064A\u0627\u0645 \u0627\u0644\u064A\u0648\u0645: {reason}",fast_disliked:"\u064A\u0643\u0631\u0647 \u0627\u0644\u0635\u064A\u0627\u0645 \u0627\u0644\u064A\u0648\u0645: {reason}",fast_recommended:"\u0635\u064A\u0627\u0645 \u0645\u0633\u062A\u062D\u0628 \u0627\u0644\u064A\u0648\u0645: {reason}",fast_tomorrow:"\u063A\u062F\u0627\u064B \u0635\u064A\u0627\u0645 \u0645\u0633\u062A\u062D\u0628: {reason}","fast.monday":"\u0627\u0644\u0627\u062B\u0646\u064A\u0646","fast.thursday":"\u0627\u0644\u062E\u0645\u064A\u0633","fast.white_days":"\u0627\u0644\u0623\u064A\u0627\u0645 \u0627\u0644\u0628\u064A\u0636","fast.tasua":"\u062A\u0627\u0633\u0648\u0639\u0627\u0621","fast.ashura":"\u0639\u0627\u0634\u0648\u0631\u0627\u0621","fast.dhu_al_hijjah":"\u0623\u0648\u0627\u0626\u0644 \u0630\u064A \u0627\u0644\u062D\u062C\u0629","fast.arafat":"\u064A\u0648\u0645 \u0639\u0631\u0641\u0629","fast.six_shawwal":"\u0633\u062A \u0645\u0646 \u0634\u0648\u0627\u0644","fast.eid_al_fitr":"\u0639\u064A\u062F \u0627\u0644\u0641\u0637\u0631","fast.eid_al_adha":"\u0639\u064A\u062F \u0627\u0644\u0623\u0636\u062D\u0649","fast.tashriq":"\u0623\u064A\u0627\u0645 \u0627\u0644\u062A\u0634\u0631\u064A\u0642","fast.day_of_doubt":"\u064A\u0648\u0645 \u0627\u0644\u0634\u0643","fast.friday_alone":"\u0625\u0641\u0631\u0627\u062F \u0627\u0644\u062C\u0645\u0639\u0629","fast.saturday_alone":"\u0625\u0641\u0631\u0627\u062F \u0627\u0644\u0633\u0628\u062A",show_month:"\u0645\u0648\u0627\u0642\u064A\u062A \u0627\u0644\u0634\u0647\u0631",show_day:"\u0627\u0644\u0639\u0648\u062F\u0629 \u0625\u0644\u0649 \u0627\u0644\u064A\u0648\u0645",previous_month:"\u0627\u0644\u0634\u0647\u0631 \u0627\u0644\u0633\u0627\u0628\u0642",next_month:"\u0627\u0644\u0634\u0647\u0631 \u0627\u0644\u062A\u0627\u0644\u064A",print:"\u0637\u0628\u0627\u0639\u0629",loading:"\u062C\u0627\u0631\u064D \u0627\u0644\u062A\u062D\u0645\u064A\u0644\u2026",month_error:"\u062A\u0639\u0630\u0631 \u062A\u062D\u0645\u064A\u0644 \u0645\u0648\u0627\u0642\u064A\u062A \u0627\u0644\u0634\u0647\u0631",hijri_short:"\u0647\u062C\u0631\u064A",timetable:"\u0645\u0648\u0627\u0642\u064A\u062A \u0627\u0644\u0635\u0644\u0627\u0629",print_jumua_note:"\u064A\u0648\u0645 \u0627\u0644\u062C\u0645\u0639\u0629\u060C \u064A\u0639\u0637\u064A \u0639\u0645\u0648\u062F \u0627\u0644\u0638\u0647\u0631 \u0648\u0642\u062A \u0635\u0644\u0627\u0629 \u0627\u0644\u062C\u0645\u0639\u0629.",print_iqamah_note:"\u062A\u062D\u062A \u0643\u0644 \u0648\u0642\u062A: \u0627\u0644\u0625\u0642\u0627\u0645\u0629.",view:"\u0627\u0644\u0639\u0631\u0636",size:"\u0627\u0644\u062D\u062C\u0645",times:"\u0627\u0644\u0623\u0648\u0642\u0627\u062A \u0627\u0644\u0645\u0639\u0631\u0648\u0636\u0629",show_iqamah:"\u0625\u0638\u0647\u0627\u0631 \u0627\u0644\u0625\u0642\u0627\u0645\u0629",show_jumua:"\u0627\u0644\u062C\u0645\u0639\u0629 \u0628\u062F\u0644 \u0627\u0644\u0638\u0647\u0631 \u064A\u0648\u0645 \u0627\u0644\u062C\u0645\u0639\u0629",show_location:"\u0625\u0638\u0647\u0627\u0631 \u0627\u0633\u0645 \u0627\u0644\u0645\u0648\u0642\u0639",show_timeline:"\u0625\u0638\u0647\u0627\u0631 \u0634\u0631\u064A\u0637 \u0627\u0644\u064A\u0648\u0645",show_makruh:"\u0625\u0638\u0647\u0627\u0631 \u0623\u0648\u0642\u0627\u062A \u0627\u0644\u0643\u0631\u0627\u0647\u0629",show_fasting:"\u0625\u0638\u0647\u0627\u0631 \u0635\u064A\u0627\u0645 \u0627\u0644\u064A\u0648\u0645",ramadan_mode:"\u0642\u0633\u0645 \u0631\u0645\u0636\u0627\u0646",events_count:"\u0639\u062F\u062F \u0627\u0644\u0645\u0646\u0627\u0633\u0628\u0627\u062A","section.times":"\u0627\u0644\u0623\u0648\u0642\u0627\u062A","section.display":"\u0627\u0644\u0623\u0642\u0633\u0627\u0645","section.ramadan":"\u0631\u0645\u0636\u0627\u0646 \u0648\u0627\u0644\u0635\u064A\u0627\u0645","view.day":"\u0627\u0644\u064A\u0648\u0645","view.month":"\u0627\u0644\u0634\u0647\u0631 (\u062C\u062F\u0648\u0644 \u0642\u0627\u0628\u0644 \u0644\u0644\u0637\u0628\u0627\u0639\u0629)",show_ramadan:"\u0625\u0645\u0633\u0627\u0643\u064A\u0629 \u0631\u0645\u0636\u0627\u0646",ramadan_unknown:"\u062A\u0627\u0631\u064A\u062E \u0631\u0645\u0636\u0627\u0646 \u0627\u0644\u0642\u0627\u062F\u0645 \u063A\u064A\u0631 \u0645\u0639\u0631\u0648\u0641 \u0628\u0639\u062F.","view.ramadan":"\u0631\u0645\u0636\u0627\u0646 (\u062C\u062F\u0648\u0644 \u0642\u0627\u0628\u0644 \u0644\u0644\u0637\u0628\u0627\u0639\u0629)","size.compact":"\u0645\u0636\u063A\u0648\u0637","size.normal":"\u0639\u0627\u062F\u064A","size.large":"\u0643\u0628\u064A\u0631 (\u062C\u0647\u0627\u0632 \u0644\u0648\u062D\u064A)","ramadan_mode.auto":"\u062E\u0644\u0627\u0644 \u0631\u0645\u0636\u0627\u0646","ramadan_mode.on":"\u062F\u0627\u0626\u0645\u0627\u064B","ramadan_mode.off":"\u0623\u0628\u062F\u0627\u064B","help.ramadan_mode":"\u0627\u0644\u0639\u062F \u0627\u0644\u062A\u0646\u0627\u0632\u0644\u064A \u0644\u0644\u0625\u0641\u0637\u0627\u0631 \u0623\u0648 \u0627\u0644\u0625\u0645\u0633\u0627\u0643\u060C \u0648\u064A\u0648\u0645 \u0631\u0645\u0636\u0627\u0646 \u0648\u0627\u0644\u0644\u064A\u0644\u0629 \u0627\u0644\u0645\u0628\u0627\u0631\u0643\u0629. \u062F\u0627\u0626\u0645\u0627\u064B: \u0623\u064A\u0636\u0627\u064B \u0644\u0635\u064A\u0627\u0645 \u0627\u0644\u062A\u0637\u0648\u0639 \u062E\u0627\u0631\u062C \u0631\u0645\u0636\u0627\u0646.","help.show_fasting":"\u062E\u0627\u0631\u062C \u0631\u0645\u0636\u0627\u0646: \u0635\u064A\u0627\u0645 \u0645\u0633\u062A\u062D\u0628 \u0627\u0644\u064A\u0648\u0645 \u0623\u0648 \u063A\u062F\u0627\u064B\u060C \u0623\u0648 \u064A\u0648\u0645 \u064A\u062D\u0631\u0645 \u0641\u064A\u0647 \u0627\u0644\u0635\u064A\u0627\u0645.","help.times":"\u0627\u0644\u0625\u0645\u0633\u0627\u0643 \u0648\u0627\u0644\u062A\u0647\u062C\u062F \u0644\u062D\u0638\u0627\u062A: \u0644\u0627 \u062A\u064F\u0628\u0631\u0632 \u0623\u0628\u062F\u0627\u064B \u0643\u0627\u0644\u0635\u0644\u0627\u0629 \u0627\u0644\u062D\u0627\u0644\u064A\u0629.",ah:"\u0647\u0640","month.1":"\u0645\u062D\u0631\u0645","month.2":"\u0635\u0641\u0631","month.3":"\u0631\u0628\u064A\u0639 \u0627\u0644\u0623\u0648\u0644","month.4":"\u0631\u0628\u064A\u0639 \u0627\u0644\u0622\u062E\u0631","month.5":"\u062C\u0645\u0627\u062F\u0649 \u0627\u0644\u0623\u0648\u0644\u0649","month.6":"\u062C\u0645\u0627\u062F\u0649 \u0627\u0644\u0622\u062E\u0631\u0629","month.7":"\u0631\u062C\u0628","month.8":"\u0634\u0639\u0628\u0627\u0646","month.9":"\u0631\u0645\u0636\u0627\u0646","month.10":"\u0634\u0648\u0627\u0644","month.11":"\u0630\u0648 \u0627\u0644\u0642\u0639\u062F\u0629","month.12":"\u0630\u0648 \u0627\u0644\u062D\u062C\u0629","event.islamic_new_year":"\u0631\u0623\u0633 \u0627\u0644\u0633\u0646\u0629 \u0627\u0644\u0647\u062C\u0631\u064A\u0629","event.ashura":"\u0639\u0627\u0634\u0648\u0631\u0627\u0621","event.mawlid_al_nabi":"\u0627\u0644\u0645\u0648\u0644\u062F \u0627\u0644\u0646\u0628\u0648\u064A","event.al_isra_wal_miraj":"\u0627\u0644\u0625\u0633\u0631\u0627\u0621 \u0648\u0627\u0644\u0645\u0639\u0631\u0627\u062C","event.laylat_al_barahah":"\u0644\u064A\u0644\u0629 \u0627\u0644\u0646\u0635\u0641 \u0645\u0646 \u0634\u0639\u0628\u0627\u0646","event.first_day_of_ramadan":"\u0623\u0648\u0644 \u0631\u0645\u0636\u0627\u0646","event.last_10_nights_of_ramadan":"\u0627\u0644\u0639\u0634\u0631 \u0627\u0644\u0623\u0648\u0627\u062E\u0631 \u0645\u0646 \u0631\u0645\u0636\u0627\u0646","event.laylat_al_qadr":"\u0644\u064A\u0644\u0629 \u0627\u0644\u0642\u062F\u0631","event.eid_al_fitr":"\u0639\u064A\u062F \u0627\u0644\u0641\u0637\u0631","event.10_most_blessed_days":"\u0627\u0644\u0639\u0634\u0631 \u0627\u0644\u0623\u0648\u0627\u0626\u0644 \u0645\u0646 \u0630\u064A \u0627\u0644\u062D\u062C\u0629","event.day_of_arafat":"\u064A\u0648\u0645 \u0639\u0631\u0641\u0629","event.eid_al_adha":"\u0639\u064A\u062F \u0627\u0644\u0623\u0636\u062D\u0649","event.tasua":"\u062A\u0627\u0633\u0648\u0639\u0627\u0621","event.day_of_tarwiyah":"\u064A\u0648\u0645 \u0627\u0644\u062A\u0631\u0648\u064A\u0629","event.days_of_tashriq":"\u0623\u064A\u0627\u0645 \u0627\u0644\u062A\u0634\u0631\u064A\u0642","event.white_days":"\u0627\u0644\u0623\u064A\u0627\u0645 \u0627\u0644\u0628\u064A\u0636","event.monday_fast":"\u0635\u064A\u0627\u0645 \u0627\u0644\u0627\u062B\u0646\u064A\u0646","event.thursday_fast":"\u0635\u064A\u0627\u0645 \u0627\u0644\u062E\u0645\u064A\u0633","event.six_days_of_shawwal":"\u0633\u062A \u0645\u0646 \u0634\u0648\u0627\u0644","event.odd_night":"\u0644\u064A\u0644\u0629 \u0648\u062A\u0631"},ms:{shuruq:"Matahari Terbit",dhuhr:"Zuhur",asr:"Asar",isha:"Isyak",hijri_date:"Tarikh Hijri",next_events:"Acara akan datang",qibla:"Kiblat"},de:{fajr:"Fadschr",shuruq:"Sonnenaufgang",isha:"Ischa",hijri_date:"Hidschri-Datum",next_events:"N\xE4chste Ereignisse",qibla:"Qibla"},tr:{fajr:"Sabah",shuruq:"G\xFCne\u015F",dhuhr:"\xD6\u011Fle",asr:"\u0130kindi",maghrib:"Ak\u015Fam",isha:"Yats\u0131",hijri_date:"Hicri tarih",next_events:"Sonraki etkinlikler",qibla:"K\u0131ble"},zh:{fajr:"\u6668\u793C",shuruq:"\u65E5\u51FA",dhuhr:"\u664C\u793C",asr:"\u6661\u793C",maghrib:"\u660F\u793C",isha:"\u5BB5\u793C",hijri_date:"\u5E0C\u5409\u6765\u5386\u65E5\u671F",next_events:"\u4E0B\u4E00\u4E2A\u8282\u65E5",qibla:"\u671D\u5411"},it:{shuruq:"Alba",hijri_date:"Data Hijri",next_events:"Prossimi eventi",qibla:"Qibla"},es:{fajr:"Fayr",shuruq:"Amanecer",hijri_date:"Fecha Hijri",next_events:"Pr\xF3ximos eventos",qibla:"Qibla"},ur:{fajr:"\u0641\u062C\u0631",shuruq:"\u0637\u0644\u0648\u0639 \u0622\u0641\u062A\u0627\u0628",dhuhr:"\u0638\u06C1\u0631",asr:"\u0639\u0635\u0631",maghrib:"\u0645\u063A\u0631\u0628",isha:"\u0639\u0634\u0627\u0621",hijri_date:"\u06C1\u062C\u0631\u06CC \u062A\u0627\u0631\u06CC\u062E",next_events:"\u0627\u06AF\u0644\u06D2 \u0648\u0627\u0642\u0639\u0627\u062A",qibla:"\u0642\u0628\u0644\u06C1"},fa:{fajr:"\u0635\u0628\u062D",shuruq:"\u0637\u0644\u0648\u0639",dhuhr:"\u0638\u0647\u0631",asr:"\u0639\u0635\u0631",maghrib:"\u0645\u063A\u0631\u0628",isha:"\u0639\u0634\u0627",hijri_date:"\u062A\u0627\u0631\u06CC\u062E \u0647\u062C\u0631\u06CC",next_events:"\u0631\u0648\u06CC\u062F\u0627\u062F\u0647\u0627\u06CC \u0628\u0639\u062F\u06CC",qibla:"\u0642\u0628\u0644\u0647"}};function Vt(n){let t=(n??"en").toLowerCase().split(/[-_]/)[0];return t in Kt?t:"en"}function g(n,t,e={}){return(Kt[Vt(n)][t]??Wt[t]??t).replace(/\{(\w+)\}/g,(i,s)=>e[s]??"")}function B(n){return["ar","ur","fa"].includes(Vt(n))}var X="muslim_calendar",gt=["imsak","fajr","shuruq","dhuhr","asr","maghrib","isha","tahajjud"],Zt=["fajr","shuruq","dhuhr","asr","maghrib","isha"],Me=["fajr","shuruq","dhuhr","asr","maghrib","isha"],G=new Set(["fajr","dhuhr","asr","maghrib","isha"]),yt=["compact","normal","large"],bt=["day","month","ramadan"],vt=["auto","on","off"];function Xt(n){let t=(i,s,r)=>s.includes(i)?i:r,e=Array.isArray(n.times)?gt.filter(i=>n.times.includes(i)):Zt,a=Number(n.events_count??2);return{type:n.type,device:n.device||void 0,view:t(n.view,bt,"day"),size:t(n.size,yt,"normal"),times:e.length?e:Zt,show_iqamah:n.show_iqamah===!0,show_jumua:n.show_jumua!==!1,show_location:n.show_location===!0,show_clock:n.show_clock!==!1,show_timeline:n.show_timeline!==!1,show_makruh:n.show_makruh!==!1,show_fasting:n.show_fasting!==!1,show_events:n.show_events!==!1,events_count:Number.isFinite(a)?Math.min(5,Math.max(1,Math.round(a))):2,show_qibla:n.show_qibla!==!1,ramadan_mode:t(n.ramadan_mode,vt,"auto")}}function tt(n,t){return t||(Object.values(n.entities??{}).find(e=>e.platform===X&&e.device_id)?.device_id??void 0)}function W(n,t){let e={},a=tt(n,t);for(let i of Object.values(n.entities??{}))i.platform===X&&(a&&i.device_id!==a||i.translation_key&&!(i.translation_key in e)&&(e[i.translation_key]=i.entity_id));return e}function Gt(n,t){let e=tt(n,t),a=e?n.devices?.[e]:void 0;return a?.name_by_user||a?.name||""}var j,Yt=new Map;function te(n){if(j=void 0,!(typeof n!="string"||!n))try{n!==Intl.DateTimeFormat().resolvedOptions().timeZone&&(ee(n),j=n)}catch{}}function ee(n){let t=Yt.get(n);return t||(t=new Intl.DateTimeFormat("en-US",{timeZone:n,hourCycle:"h23",year:"numeric",month:"numeric",day:"numeric",hour:"numeric",minute:"numeric",second:"numeric"}),Yt.set(n,t)),t}function A(n){if(!j)return n;let t={};for(let e of ee(j).formatToParts(n))e.type!=="literal"&&(t[e.type]=Number(e.value));return new Date(t.year,t.month-1,t.day,t.hour,t.minute,t.second,n.getMilliseconds())}function ae(n){if(!j)return;let t="";try{t=(new Intl.DateTimeFormat("en-US",{timeZone:j,timeZoneName:"shortOffset"}).formatToParts(n).find(i=>i.type==="timeZoneName")?.value??"").replace(/^GMT/,"UTC")||"UTC"}catch{t=""}return[j.startsWith("Etc/")?"":(j.split("/").pop()??"").replace(/_/g," "),t].filter(Boolean).join(" \xB7 ")||void 0}function ie(n,t){let e=t.find(i=>i.to!==void 0&&n>=i.from&&n<=i.to);if(e)return e;let a;for(let i of t)i.to===void 0&&Math.abs(i.from-n)<=.04&&(!a||Math.abs(i.from-n)<Math.abs(a.from-n))&&(a=i);return a}function y(n){if(typeof n!="string"||!n||n==="unknown"||n==="unavailable")return;let t=new Date(n);return isNaN(t.getTime())?void 0:A(t)}function ne(n){return["N","NNE","NE","ENE","E","ESE","SE","SSE","S","SSW","SW","WSW","W","WNW","NW","NNW"][Math.round(n/22.5)%16]}function et(n,t){return Math.max(0,Math.ceil((n.getTime()-t.getTime())/6e4))}function se(n,t){let e=-1;return n.forEach(({key:a,at:i},s)=>{i&&i<=t&&Me.includes(a)&&(e=s)}),e}function re(n){return n.toLowerCase().replace(/ /g,"_").replace(/'/g,"").replace(/-/g,"_")}function C(n,t){let e=new Date(t.getFullYear(),t.getMonth(),t.getDate()).getTime(),a=(n.getTime()-e)/864e5;return Math.min(1,Math.max(0,a))}function oe(n){if(!n)return[];let t=[];for(let e of["tulu","istiwa","ghurub"]){let a=y(n[`${e}_start`]),i=y(n[`${e}_end`]);a&&i&&i>a&&t.push({name:e,start:a,end:i})}return t}function de(n,t){return n.find(e=>e.start<=t&&t<e.end)}function he(n,t){return n==="off"?!1:n==="on"?!0:t==="on"}function le(n,t){let e=[],a=y(n),i=y(t);return a&&e.push({kind:"iftar",at:a}),i&&e.push({kind:"imsak",at:i}),e.sort((s,r)=>s.at.getTime()-r.at.getTime()),e[0]}function z(n){let t=e=>String(e).padStart(2,"0");return`${n.getFullYear()}-${t(n.getMonth()+1)}-${t(n.getDate())}`}function me(n,t=0){let e=new Date(n.getFullYear(),n.getMonth()+t,1),a=new Date(e.getFullYear(),e.getMonth()+1,0).getDate();return{first:e,days:a}}function R(n){if(typeof n!="string")return;let t=/^(\d{1,2})-(\d{1,2})-(\d{3,4})$/.exec(n);if(t)return{day:Number(t[1]),month:Number(t[2]),year:Number(t[3])}}function at(n){return n.filter(t=>t!=="tahajjud")}function b(n){return n.replace(/[&<>"']/g,t=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"})[t])}function Qt(n,t){return n.getFullYear()===t.getFullYear()&&n.getMonth()===t.getMonth()&&n.getDate()===t.getDate()}function ue(n,t,e){if(e.getDay()!==5)return;let a=y(n);if(!a)return t;if(Qt(a,e))return a;let i=new Date(a);return i.setDate(i.getDate()-7),!Qt(i,e)||t&&Math.abs(i.getTime()-t.getTime())<=5*6e4?t:i}function ce(n,t,e){let a=new Date(e.getFullYear(),e.getMonth(),e.getDate()),i;if(Number(n?.hijri_month)===9&&Number(n?.hijri_day)>0)i=new Date(a),i.setDate(i.getDate()-(Number(n.hijri_day)-1));else{let s=t?.event_first_day_of_ramadan;typeof s=="string"&&/^\d{4}-\d{2}-\d{2}$/.test(s)&&(i=new Date(`${s}T00:00:00`))}if(!(!i||isNaN(i.getTime())))return i.setDate(i.getDate()-1),{first:i,days:32}}function pe(n){return n.filter(t=>R(t.hijri)?.month===9)}function fe(n){let t=(a,i)=>a.map(s=>({value:s,label:g(n,`${i}${s}`)})),e=a=>({name:a,selector:{boolean:{}}});return{schema:[{name:"device",selector:{device:{integration:X}}},{type:"grid",name:"",schema:[{name:"view",selector:{select:{mode:"dropdown",options:t(bt,"view.")}}},{name:"size",selector:{select:{mode:"dropdown",options:t(yt,"size.")}}}]},{type:"expandable",name:"times_section",flatten:!0,title:g(n,"section.times"),schema:[{name:"times",selector:{select:{multiple:!0,mode:"list",options:t(gt,"")}}},{type:"grid",name:"",schema:[e("show_iqamah"),e("show_jumua")]}]},{type:"expandable",name:"display_section",flatten:!0,title:g(n,"section.display"),schema:[{type:"grid",name:"",schema:[e("show_location"),e("show_clock"),e("show_timeline"),e("show_makruh"),e("show_events"),e("show_qibla")]},{name:"events_count",selector:{number:{min:1,max:5,mode:"slider"}}}]},{type:"expandable",name:"ramadan_section",flatten:!0,title:g(n,"section.ramadan"),schema:[{name:"ramadan_mode",selector:{select:{mode:"dropdown",options:t(vt,"ramadan_mode.")}}},e("show_fasting")]}],computeLabel:a=>g(n,a.name),computeHelper:a=>{let i=`help.${a.name}`,s=g(n,i);return s===i?void 0:s}}}async function _e(n,t,e,a){let s=(await n.callWS({type:"call_service",domain:"muslim_calendar",service:"get_times",service_data:{...t?{device_id:[t]}:{},date:e,days:a},return_response:!0})).response.locations[0];return{location:s?.name??"",method:s?.method??"",days:s?.days??[]}}function wt(n,t){let e=R(t);return e?`${e.day} ${g(n,`month.${e.month}`)}`:t}function $t(n,t){let e=R(t[0]?.hijri),a=R(t[t.length-1]?.hijri);if(!e||!a)return"";let i=g(n,"ah"),s=r=>g(n,`month.${r}`);return e.month===a.month&&e.year===a.year?`${s(e.month)} ${e.year} ${i}`:e.year===a.year?`${s(e.month)} \u2013 ${s(a.month)} ${a.year} ${i}`:`${s(e.month)} ${e.year} \u2013 ${s(a.month)} ${a.year} ${i}`}function xt(n,t){let e=t.toLocaleDateString(n,{month:"long",year:"numeric"});return e.charAt(0).toLocaleUpperCase(n)+e.slice(1)}function kt(n,t,e){return t==="dhuhr"&&e&&n.jumua?n.jumua:n[t]??""}function ge(n,t,e,a,i){let s=at(a),r=A(new Date),l=`${r.getFullYear()}-${String(r.getMonth()+1).padStart(2,"0")}-${String(r.getDate()).padStart(2,"0")}`,d=s.map(p=>`<th>${b(g(n,p))}</th>`).join(""),o=e.days.map(p=>{let _=new Date(`${p.date}T12:00:00`),w=_.toLocaleDateString(n,{weekday:"short"}),v=s.map(K=>{let N=i.iqamah?p.iqamah?.[K]:void 0;return`<td>${b(kt(p,K,i.jumua))}${N?`<small>${b(N)}</small>`:""}</td>`}).join("");return`<tr class="${[p.weekday==="friday"?"friday":"",p.date===l?"today":""].join(" ").trim()}"><th>${_.getDate()}</th><td class="wd">${b(w)}</td><td class="hijri">${b(wt(n,p.hijri))}</td>${v}</tr>`}).join(""),c=`${g(n,"timetable")} \xB7 ${i.title??xt(n,t)}`,f=[e.location,i.subtitle??$t(n,e.days)].filter(Boolean).map(b).join(" \xB7 "),h=[i.jumua?g(n,"print_jumua_note"):"",i.iqamah?g(n,"print_iqamah_note"):""].filter(Boolean).map(p=>`<p class="note">${b(p)}</p>`).join("");return`<!DOCTYPE html>
<html lang="${b(n??"en")}" dir="${B(n)?"rtl":"ltr"}">
<head><meta charset="utf-8"><title>${b(c)}</title>
<style>
  @page { size: A4 portrait; margin: 12mm; }
  body { font-family: system-ui, sans-serif; color: #111; margin: 0; }
  h1 { font-size: 18pt; margin: 0 0 2mm; }
  .sub { font-size: 11pt; color: #444; margin: 0 0 4mm; }
  table { width: 100%; border-collapse: collapse; font-size: 9.5pt; font-variant-numeric: tabular-nums; }
  th, td { border: 0.5pt solid #999; padding: 1.2mm 1.5mm; text-align: center; }
  thead th { background: #e8e8e8; }
  td.wd, td.hijri { text-align: start; }
  tr.friday { background: #f2f2f2; font-weight: 600; }
  tr.today { outline: 1.5pt solid #000; }
  small { display: block; font-size: 7.5pt; color: #555; font-weight: 400; }
  .note { font-size: 8pt; color: #555; margin: 2mm 0 0; }
  footer { font-size: 8pt; color: #777; margin-top: 3mm; }
</style></head>
<body>
<h1>${b(c)}</h1>
<p class="sub">${f}</p>
<table><thead><tr><th>#</th><th></th><th>${b(g(n,"hijri_date"))}</th>${d}</tr></thead>
<tbody>${o}</tbody></table>
${h}
<footer>Muslim Calendar${e.method?` \xB7 ${b(e.method)}`:""}</footer>
</body></html>`}function ye(n){let t=document.createElement("iframe");t.setAttribute("aria-hidden","true"),Object.assign(t.style,{position:"fixed",right:"0",bottom:"0",width:"0",height:"0",border:"0"}),document.body.appendChild(t);let e=t.contentDocument,a=t.contentWindow;if(!e||!a){t.remove();return}e.open(),e.write(n),e.close(),a.focus(),a.addEventListener("afterprint",()=>t.remove()),setTimeout(()=>{a.print(),setTimeout(()=>t.remove(),6e4)},50)}var H=class extends k{constructor(){super(...arguments);this._view="day";this._shift=0}setConfig(e){if(!e)throw new Error("Invalid configuration");this._config=Xt(e),this._view=this._config.view}getCardSize(){return this._view!=="day"?12:this._config?.size==="compact"?2:this._config?.size==="large"?8:6}getGridOptions(){let e=this._config?.size;return{columns:e==="compact"?6:12,min_columns:e==="compact"?3:6,rows:"auto"}}static getStubConfig(){return{}}static getConfigForm(){return fe(be())}connectedCallback(){super.connectedCallback(),this._timer=window.setInterval(()=>this.requestUpdate(),3e4)}disconnectedCallback(){super.disconnectedCallback(),window.clearInterval(this._timer)}shouldUpdate(e){if(!e.has("hass")||e.size>1)return!0;let a=e.get("hass");return!a||!this.hass?!0:Object.values(W(this.hass,this._config?.device)).some(s=>a.states[s]!==this.hass.states[s])}updated(){this._view!=="day"&&this._loadMonth()}get _lang(){return this.hass?.locale?.language??this.hass?.language}_t(e,a){return g(this._lang,e,a)}_time(e){if(!e)return"--:--";let a=this.hass?.locale?.time_format==="12";return e.toLocaleTimeString(this._lang,{hour:"2-digit",minute:"2-digit",hour12:a})}_duration(e){let a=Math.floor(e/60),i=e%60;return a?this._t("hours",{h:String(a),m:String(i).padStart(2,"0")}):this._t("minutes",{m:String(i)})}render(){if(!this._config||!this.hass)return m;let e=this._config,a=W(this.hass,e.device);if(!Object.keys(a).length)return u`<ha-card><div class="empty">${this._t("not_found")}</div></ha-card>`;let i=s=>a[s]?this.hass.states[a[s]]:void 0;return te(i("next_prayer")?.attributes.time_zone),u`
      <ha-card class="size-${e.size}" dir=${B(this._lang)?"rtl":"ltr"}>
        <div class="card">
          ${this._view==="day"?this._renderDay(e,i,A(new Date)):this._renderMonth(e,i)}
        </div>
      </ha-card>
    `}_renderDay(e,a,i){let s=e.size==="compact",r=y(a("dhuhr")?.state),l=e.show_jumua?ue(a("jumua")?.state,r,i):void 0,d=e.times.map(v=>({key:v,label:v==="dhuhr"&&l?"jumua":v,at:v==="dhuhr"&&l?l:y(a(v)?.state),iqamah:G.has(v)?y(a(`iqamah_${v}`)?.state):void 0})),o=se(d,i),c=a("next_prayer"),f=c?.attributes.next_prayer_key??"",h=y(c?.attributes.next_prayer_timestamp),p=he(e.ramadan_mode,a("ramadan")?.state),_=oe(a("makruh_time")?.attributes),w=e.show_makruh?de(_,i):void 0;return u`
      ${this._renderHeader(e,s?a("hijri_date"):void 0)}
      ${p?this._renderRamadan(a,i,s):m}
      <div class="prayers" style="--count: ${d.length}">
        ${d.map(({key:v,label:jt,at:K,iqamah:N},At)=>u`
            <div class="prayer ${At===o?"current":""} ${v===f&&G.has(v)?"next":""}">
              <span class="label">${this._t(jt)}</span>
              <span class="time">${this._time(K)}</span>
              ${e.show_iqamah&&N&&!s?u`<span class="iqamah">${this._t("iqamah_short")} ${this._time(N)}</span>`:m}
            </div>
          `)}
      </div>
      ${h?this._renderNext(f,h,i):m}
      ${w?u`<div class="makruh-now">${this._t("makruh_now",{name:this._t(`makruh.${w.name}`),time:this._time(w.end)})}</div>`:m}
      ${s?m:u`
            ${e.show_timeline?this._renderTimeline(d,e.show_makruh?_:[],i):m}
            ${e.show_fasting&&!p?this._renderFasting(a,i):m}
            ${this._renderInfo(a("hijri_date"),i,e.show_qibla?a("qibla_direction"):void 0)}
            ${e.show_events?this._renderEvents(a("events"),i,e.events_count):m}
          `}
    `}_renderHeader(e,a){let i=e.show_location?Gt(this.hass,e.device):"",s=a?this._hijriText(a):"",r=ae(new Date);return!i&&!s&&!r?m:u`
      <div class="header">
        <span class="location">
          ${i}
          ${r?u`<span class="zone small"><ha-icon icon="mdi:earth"></ha-icon>${r}</span>`:m}
        </span>
        ${s?u`<span class="hijri small">${s}</span>`:m}
      </div>
    `}_renderNext(e,a,i){let s=this._duration(et(a,i));return u`<div class="next-line">${this._t("next_prayer",{prayer:this._t(e),time:s})}</div>`}_renderTimeline(e,a,i){let s=h=>`${(C(h,i)*100).toFixed(2)}%`,r=this._isRtl?"right":"left",l=[...a.map(h=>({from:C(h.start,i),to:C(h.end,i),text:`${this._t(`makruh.${h.name}`)} ${this._time(h.start)}\u2013${this._time(h.end)}`})),...e.filter(({at:h})=>h&&h.getDate()===i.getDate()).map(({label:h,at:p})=>({from:C(p,i),text:`${this._t(h)} ${this._time(p)}`}))],d=h=>{let p=h.currentTarget.getBoundingClientRect();if(!p.width)return;let _=(h.clientX-p.left)/p.width;this._isRtl&&(_=1-_),this._picked=ie(_,l)},o=this._picked&&l.find(h=>h.text===this._picked.text),c=o?o.to!==void 0?(o.from+o.to)/2:o.from:0,f=c<.12?"start":c>.88?"end":"middle";return u`
      <div class="timeline" role="img" aria-label=${this._t("timeline")}>
        ${o?u`<div class="pick-row"><span class="pick pick-${f}" style="${r}: ${(c*100).toFixed(2)}%">${o.text}</span></div>`:m}
        <div class="track" @click=${d}>
          ${a.map(h=>{let p=C(h.start,i)*100,_=Math.max(.6,C(h.end,i)*100-p);return u`<div
              class="makruh"
              style="${r}: ${p.toFixed(2)}%; width: ${_.toFixed(2)}%"
              title="${this._t(`makruh.${h.name}`)} ${this._time(h.start)}–${this._time(h.end)}"
            ></div>`})}
          ${e.map(({key:h,label:p,at:_})=>_&&_.getDate()===i.getDate()?u`<div
                  class="tick ${G.has(h)?"prayer-tick":""}"
                  style="${r}: ${s(_)}"
                  title="${this._t(p)} ${this._time(_)}"
                ></div>`:m)}
          <div class="now" style="${r}: ${s(i)}"></div>
        </div>
        <div class="tick-labels" aria-hidden="true">
          ${[0,6,12,18,24].map(h=>u`<span style="${r}: ${h/24*100}%">${String(h).padStart(2,"0")}</span>`)}
        </div>
        ${a.length?u`<div class="legend"><span class="swatch"></span>${this._t("makruh_legend")}</div>`:m}
      </div>
    `}get _isRtl(){return B(this._lang)}_renderRamadan(e,a,i){let s=e("ramadan"),r=s?.attributes.day,l=e("iftar"),d=e("suhur"),o=le(l?.attributes.time,d?.attributes.time),c=e("sacred_night"),f=c?.state==="on"?c.attributes.name:void 0,h=y(d?.attributes.time),p=y(l?.attributes.time);return u`
      <div class="ramadan">
        <div class="ramadan-title">
          <ha-icon icon="mdi:star-crescent"></ha-icon>
          <span>
            ${s?.state==="on"?r?this._t("ramadan_day",{day:String(r)}):this._t("month.9"):this._t("suhur_iftar")}
          </span>
          ${f?u`<span class="night">${this._t(`event.${re(f)}`)}</span>`:m}
          ${i?m:u`<button class="icon-button" title=${this._t("show_ramadan")} @click=${()=>this._setView("ramadan")}>
                <ha-icon icon="mdi:table-clock"></ha-icon>
              </button>`}
        </div>
        ${o?u`<div class="countdown">
              ${this._t(o.kind==="iftar"?"iftar_in":"imsak_in",{time:this._duration(et(o.at,a))})}
            </div>`:m}
        ${i?m:u`<div class="ramadan-times">
              <span>${this._t("imsak")} ${this._time(h)}</span>
              <span>${this._t("iftar")} ${this._time(p)}</span>
            </div>`}
      </div>
    `}_renderFasting(e,a){let i=e("fasting_recommended"),s=e("fasting_forbidden"),r=e("iftar"),l=[],d=o=>(Array.isArray(o)?o:[]).map(c=>this._t(`fast.${c}`)).join(", ");if(s?.state==="on"){let o=s.attributes.kind==="haram"?"fast_forbidden":"fast_disliked";l.push(u`<div class="fast ${o}">${this._t(o,{reason:this._t(`fast.${s.attributes.reason}`)})}</div>`)}else if(i?.state==="on"){let o=y(r?.attributes.time);l.push(u`<div class="fast recommended">
          ${this._t("fast_recommended",{reason:d(i.attributes.reasons)})}
          ${o&&r?.attributes.date===z(a)?u`<span class="muted">· ${this._t("iftar_in",{time:this._duration(et(o,a))})}</span>`:m}
        </div>`)}if(i?.attributes.tomorrow===!0){let o=y(e("tomorrow_imsak")?.state);l.push(u`<div class="fast tomorrow">
          ${this._t("fast_tomorrow",{reason:d(i.attributes.tomorrow_reasons)})}
          ${o?u`<span class="muted">· ${this._t("imsak")} ${this._time(o)}</span>`:m}
        </div>`)}return l.length?u`<div class="fasting">${l}</div>`:m}_dateShort(e){return new Date(`${e}T12:00:00`).toLocaleDateString(this._lang,{day:"numeric",month:"short",year:"numeric"})}_hijriText(e){let a=e.attributes.hijri_day,i=e.attributes.hijri_month,s=e.attributes.hijri_year;return a&&i&&s?`${a} ${this._t(`month.${i}`)} ${s} ${this._t("ah")}`:e.state??""}_renderInfo(e,a,i){let s=e?this._hijriText(e):"";return u`
      <div class="info">
        <div>
          <span class="section">${this._t("hijri_date")}</span>
          <span class="hijri">${s||"\u2014"}</span>
        </div>
        ${i?this._renderQibla(i):u`<span></span>`}
        <div class="info-end">
          ${this._config?.show_clock?u`<span class="clock">${this._time(a)}</span>`:m}
          <button class="icon-button" title=${this._t("show_month")} @click=${()=>this._setView("month")}>
            <ha-icon icon="mdi:calendar-month-outline"></ha-icon>
          </button>
        </div>
      </div>
    `}_renderEvents(e,a,i){if(!e)return m;let s=new Date(a.getFullYear(),a.getMonth(),a.getDate()),r=Object.entries(e.attributes).filter(([o,c])=>o.startsWith("event_")&&typeof c=="string"&&c).map(([o,c])=>({key:o.slice(6).replace(/-/g,"_"),date:new Date(`${c}T00:00:00`)})).filter(o=>!isNaN(o.date.getTime())&&o.date>=s).sort((o,c)=>o.date.getTime()-c.date.getTime()).slice(0,i);if(!r.length)return m;let l=new Date(s.getTime()+864e5),d=o=>o.getTime()===s.getTime()?this._t("today"):o.getTime()===l.getTime()?this._t("tomorrow"):o.toLocaleDateString(this._lang,{day:"numeric",month:"short",year:"numeric"});return u`
      <div class="events">
        <span class="section">${this._t("next_events")}</span>
        <div class="event-list">
          ${r.map(o=>u`
              <div class="event">
                <span class="event-name">${this._t(`event.${o.key}`)}</span>
                <span class="event-date">${d(o.date)}</span>
              </div>
            `)}
        </div>
      </div>
    `}_renderQibla(e){let a=parseFloat(e?.state??"");if(isNaN(a))return m;let i=(a-90)*Math.PI/180,s=Math.cos(i)*26,r=Math.sin(i)*26;return u`
      <div class="qibla">
        <svg viewBox="-35 -35 70 70" class="compass" aria-hidden="true">
          <circle r="33" fill="none" stroke="var(--divider-color)" stroke-width="1.5" />
          ${[["N",0,-25],["E",25,0],["S",0,25],["W",-25,0]].map(([l,d,o])=>Ut`<text x=${d} y=${o} text-anchor="middle" dominant-baseline="central" class="point">${l}</text>`)}
          <line x1="0" y1="0" x2=${s} y2=${r} class="needle" />
          <circle cx=${s} cy=${r} r="4" class="needle-head" />
          <circle r="3" class="needle-head" />
        </svg>
        <div class="qibla-text">
          <span class="section">${this._t("qibla")}</span>
          <span class="degrees">${a.toFixed(1)}°</span>
          <span class="cardinal">${ne(a)}</span>
        </div>
      </div>
    `}_setView(e){this._view=e,this._shift=0,this._errorKey=void 0,this._tableError=void 0}_range(e){let a=tt(this.hass,this._config?.device);if(this._view==="ramadan"){let r=W(this.hass,this._config?.device),l=e??(o=>r[o]?this.hass.states[r[o]]:void 0),d=ce(l("hijri_date")?.attributes,l("events")?.attributes,A(new Date));return d?{key:`${a??""}/ramadan/${z(d.first)}`,...d,device:a}:void 0}let{first:i,days:s}=me(A(new Date),this._shift);return{key:`${a??""}/${z(i)}`,first:i,days:s,device:a}}async _loadMonth(){if(!this.hass)return;let e=this._range();if(!e)return;let{key:a,first:i,days:s,device:r}=e;if(!(this._table?.key===a||this._loading===a||this._errorKey===a)){this._loading=a,this._tableError=void 0;try{let l=await _e(this.hass,r,z(i),s);this._view==="ramadan"&&(l.days=pe(l.days)),this._loading===a&&(this._table={...l,key:a})}catch(l){this._loading===a&&(this._errorKey=a,this._tableError=l?.message??String(l))}finally{this._loading===a&&(this._loading=void 0)}}}_renderMonth(e,a){let i=this._range(a),s=this._view==="ramadan",r=i&&this._table?.key===i.key?this._table:void 0,l=at(e.times),d=z(A(new Date)),o=s?`${this._t("month.9")} ${r?R(r.days[0]?.hijri)?.year??"":""}`.trim():xt(this._lang,i.first),c=s?r?.days.length?`${this._dateShort(r.days[0].date)} \u2013 ${this._dateShort(r.days[r.days.length-1].date)}`:"":r?$t(this._lang,r.days):"",f=()=>r&&i&&ye(ge(this._lang,i.first,r,e.times,{iqamah:e.show_iqamah,jumua:e.show_jumua,title:s?o:void 0,subtitle:s?c:void 0}));return u`
      <div class="month-header">
        ${s?m:u`<button class="icon-button" title=${this._t("previous_month")} @click=${()=>this._shift-=1}>
              <ha-icon icon=${this._isRtl?"mdi:chevron-right":"mdi:chevron-left"}></ha-icon>
            </button>`}
        <div class="month-title">
          <span class="title">${o}</span>
          <span class="sub">${[e.show_location?r?.location:"",c].filter(Boolean).join(" \xB7 ")}</span>
        </div>
        ${s?m:u`<button class="icon-button" title=${this._t("next_month")} @click=${()=>this._shift+=1}>
              <ha-icon icon=${this._isRtl?"mdi:chevron-left":"mdi:chevron-right"}></ha-icon>
            </button>`}
        <button class="icon-button" title=${this._t("print")} ?disabled=${!r} @click=${f}>
          <ha-icon icon="mdi:printer-outline"></ha-icon>
        </button>
        <button
          class="icon-button"
          title=${this._t(s?"show_month":"show_ramadan")}
          @click=${()=>this._setView(s?"month":"ramadan")}
        >
          <ha-icon icon=${s?"mdi:calendar-month-outline":"mdi:star-crescent"}></ha-icon>
        </button>
        <button class="icon-button" title=${this._t("show_day")} @click=${()=>this._setView("day")}>
          <ha-icon icon="mdi:view-day-outline"></ha-icon>
        </button>
      </div>
      ${i?this._tableError?u`<div class="empty">${this._t("month_error")} (${this._tableError})</div>`:r?u`
              <div class="table-wrap">
                <table class="month">
                  <thead>
                    <tr>
                      <th></th>
                      <th class="hijri-col">${this._t(s?"month.9":"hijri_short")}</th>
                      ${l.map(h=>u`<th>${this._t(h)}</th>`)}
                    </tr>
                  </thead>
                  <tbody>
                    ${r.days.map((h,p)=>{let _=new Date(`${h.date}T12:00:00`);return u`
                        <tr class="${h.weekday==="friday"?"friday":""} ${h.date===d?"today":""}">
                          <th>
                            ${_.getDate()}
                            <span class="wd">${_.toLocaleDateString(this._lang,{weekday:"short"})}</span>
                          </th>
                          <td class="hijri-col">${s?p+1:wt(this._lang,h.hijri)}</td>
                          ${l.map(w=>u`<td>
                              ${kt(h,w,e.show_jumua)}
                              ${e.show_iqamah&&h.iqamah?.[w]?u`<small>${h.iqamah[w]}</small>`:m}
                            </td>`)}
                        </tr>
                      `})}
                  </tbody>
                </table>
              </div>
              ${e.show_jumua?u`<div class="note">${this._t("print_jumua_note")}</div>`:m}
            `:u`<div class="empty">${this._t("loading")}</div>`:u`<div class="empty">${this._t("ramadan_unknown")}</div>`}
    `}};H.properties={hass:{attribute:!1},_config:{state:!0},_view:{state:!0},_shift:{state:!0},_table:{state:!0},_tableError:{state:!0},_picked:{state:!0}},H.styles=nt`
    :host {
      display: block;
    }
    .card {
      padding: 12px;
      container-type: inline-size;
    }
    .empty {
      padding: 16px;
      color: var(--secondary-text-color);
    }
    .header {
      display: flex;
      justify-content: space-between;
      align-items: baseline;
      gap: 8px;
      padding: 0 4px 8px;
    }
    .location {
      font-weight: 600;
      font-size: 1.05em;
    }
    .small {
      font-size: 0.85em;
      color: var(--secondary-text-color);
    }
    .prayers {
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 4px;
    }
    @container (min-width: 520px) {
      .prayers {
        grid-template-columns: repeat(var(--count), 1fr);
      }
    }
    .size-compact .prayers {
      grid-template-columns: repeat(var(--count), 1fr);
      gap: 2px;
    }
    .prayer {
      display: flex;
      flex-direction: column;
      align-items: center;
      padding: 8px 4px;
      border-radius: var(--ha-card-border-radius, 12px);
      background: var(--secondary-background-color);
      border: 2px solid transparent;
      min-width: 0;
    }
    .size-compact .prayer {
      padding: 4px 2px;
      border-radius: 8px;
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
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
      max-width: 100%;
    }
    .size-compact .label {
      font-size: 0.65em;
      letter-spacing: 0;
    }
    .time {
      font-size: 1.1em;
      font-weight: 600;
      margin-top: 2px;
      color: var(--primary-text-color);
      font-variant-numeric: tabular-nums;
    }
    .size-compact .time {
      font-size: 0.95em;
    }
    .size-large .time {
      font-size: 1.8em;
    }
    .size-large .label {
      font-size: 0.95em;
    }
    .size-large .prayer {
      padding: 14px 6px;
    }
    .iqamah {
      font-size: 0.7em;
      color: var(--secondary-text-color);
    }
    .prayer.current .label,
    .prayer.current .time,
    .prayer.current .iqamah {
      color: var(--text-primary-color, #fff);
    }
    .next-line,
    .makruh-now {
      text-align: center;
      padding: 8px 0 0;
      color: var(--secondary-text-color);
    }
    .size-large .next-line {
      font-size: 1.3em;
    }
    .makruh-now {
      color: var(--warning-color, #f57c00);
      font-size: 0.9em;
      padding-top: 4px;
    }
    .ramadan {
      margin-bottom: 8px;
      padding: 8px 12px;
      border-radius: var(--ha-card-border-radius, 12px);
      background: color-mix(in srgb, var(--primary-color) 14%, transparent);
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 4px 12px;
    }
    .ramadan-title {
      display: flex;
      align-items: center;
      gap: 6px;
      font-weight: 600;
    }
    .ramadan-title ha-icon {
      --mdc-icon-size: 20px;
      color: var(--primary-color);
    }
    .night {
      font-weight: 400;
      font-size: 0.85em;
      color: var(--secondary-text-color);
    }
    .countdown {
      font-weight: 600;
      font-size: 1.1em;
    }
    .size-large .countdown {
      font-size: 1.5em;
    }
    .ramadan-times {
      display: flex;
      gap: 12px;
      width: 100%;
      font-size: 0.85em;
      color: var(--secondary-text-color);
    }
    .timeline {
      margin-top: 10px;
      padding: 0 4px;
    }
    .track {
      position: relative;
      height: 10px;
      border-radius: 5px;
      background: linear-gradient(
        to right,
        #1a237e 0%,
        #3949ab 20%,
        #ffb74d 28%,
        #81d4fa 40%,
        #81d4fa 65%,
        #ff8a65 76%,
        #3949ab 84%,
        #1a237e 100%
      );
      opacity: 0.9;
    }
    [dir="rtl"] .track {
      background: linear-gradient(
        to left,
        #1a237e 0%,
        #3949ab 20%,
        #ffb74d 28%,
        #81d4fa 40%,
        #81d4fa 65%,
        #ff8a65 76%,
        #3949ab 84%,
        #1a237e 100%
      );
    }
    .makruh {
      position: absolute;
      top: -2px;
      bottom: -2px;
      background: repeating-linear-gradient(
        45deg,
        var(--error-color, #c62828) 0 2px,
        transparent 2px 5px
      );
      border: 1px solid var(--error-color, #c62828);
      border-radius: 2px;
    }
    .tick {
      position: absolute;
      top: -3px;
      width: 2px;
      height: 16px;
      margin-inline-start: -1px;
      background: var(--secondary-text-color);
      opacity: 0.5;
    }
    .prayer-tick {
      opacity: 1;
      background: var(--primary-text-color);
    }
    .now {
      position: absolute;
      top: -5px;
      width: 4px;
      height: 20px;
      margin-inline-start: -2px;
      border-radius: 2px;
      background: var(--primary-color);
      box-shadow: 0 0 0 1px var(--card-background-color, #fff);
    }
    .tick-labels {
      position: relative;
      height: 1.4em;
      margin-top: 4px;
      font-size: 0.65em;
      color: var(--secondary-text-color);
    }
    .tick-labels span {
      position: absolute;
      transform: translateX(-50%);
      white-space: nowrap;
    }
    .tick-labels span:first-child {
      transform: none;
    }
    .tick-labels span:last-child {
      transform: translateX(-100%);
    }
    [dir="rtl"] .tick-labels span:last-child {
      transform: translateX(100%);
    }
    [dir="rtl"] .tick-labels span {
      transform: translateX(50%);
    }
    .legend {
      display: flex;
      align-items: center;
      gap: 6px;
      font-size: 0.7em;
      color: var(--secondary-text-color);
    }
    .swatch {
      display: inline-block;
      width: 14px;
      height: 8px;
      background: repeating-linear-gradient(45deg, var(--error-color, #c62828) 0 2px, transparent 2px 5px);
      border: 1px solid var(--error-color, #c62828);
    }
    .fasting {
      margin-top: 8px;
      padding: 6px 4px 0;
      border-top: 1px solid var(--divider-color);
      font-size: 0.9em;
    }
    .fast_forbidden {
      color: var(--error-color, #c62828);
      font-weight: 600;
    }
    .fast_disliked {
      color: var(--warning-color, #f57c00);
    }
    .recommended {
      font-weight: 600;
    }
    .muted,
    .tomorrow {
      color: var(--secondary-text-color);
      font-weight: 400;
    }
    .info,
    .events {
      border-top: 1px solid var(--divider-color);
      margin-top: 8px;
      padding: 8px 4px 0;
    }
    .info {
      display: grid;
      grid-template-columns: 1fr auto 1fr;
      align-items: center;
      gap: 8px;
    }
    .info-end {
      justify-self: end;
    }
    .info-end {
      display: flex;
      align-items: center;
      gap: 4px;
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
      font-variant-numeric: tabular-nums;
    }
    .size-large .clock {
      font-size: 2.4em;
    }
    .icon-button {
      background: none;
      border: none;
      border-radius: 50%;
      padding: 6px;
      color: var(--secondary-text-color);
      cursor: pointer;
      line-height: 0;
    }
    .icon-button:hover {
      background: var(--secondary-background-color);
      color: var(--primary-text-color);
    }
    .icon-button:disabled {
      opacity: 0.4;
      cursor: default;
    }
    .event-list {
      display: flex;
      gap: 12px;
      flex-wrap: wrap;
    }
    .event {
      display: flex;
      flex-direction: column;
      flex: 1;
      min-width: 110px;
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
      justify-content: center;
      gap: 8px;
    }
    .compass {
      width: 48px;
      height: 48px;
      flex-shrink: 0;
    }
    .zone {
      display: inline-flex;
      align-items: center;
      gap: 3px;
      margin-inline-start: 6px;
      font-weight: 400;
      white-space: nowrap;
    }
    .zone ha-icon {
      --mdc-icon-size: 14px;
    }
    .track {
      cursor: pointer;
    }
    .pick-row {
      position: relative;
      height: 1.6em;
      margin-bottom: 2px;
    }
    .pick {
      position: absolute;
      bottom: 0;
      padding: 1px 6px;
      border-radius: 4px;
      font-size: 0.75em;
      white-space: nowrap;
      background: var(--primary-color);
      color: var(--text-primary-color, #fff);
      transform: translateX(-50%);
    }
    .pick-start {
      transform: none;
    }
    .pick-end {
      transform: translateX(-100%);
    }
    [dir="rtl"] .pick-middle {
      transform: translateX(50%);
    }
    [dir="rtl"] .pick-start {
      transform: none;
    }
    [dir="rtl"] .pick-end {
      transform: translateX(100%);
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
      font-size: 1.1em;
      font-weight: 700;
    }
    .cardinal {
      color: var(--secondary-text-color);
    }
    .month-header {
      display: flex;
      align-items: center;
      gap: 2px;
      padding-bottom: 8px;
    }
    .month-title {
      flex: 1;
      display: flex;
      flex-direction: column;
      align-items: center;
      text-align: center;
    }
    .month-title .title {
      font-weight: 600;
      font-size: 1.1em;
    }
    .month-title .sub {
      font-size: 0.8em;
      color: var(--secondary-text-color);
    }
    .table-wrap {
      overflow-x: auto;
    }
    table.month {
      width: 100%;
      border-collapse: collapse;
      font-size: 0.85em;
      font-variant-numeric: tabular-nums;
    }
    table.month th,
    table.month td {
      padding: 3px 4px;
      text-align: center;
      border-bottom: 1px solid var(--divider-color);
      white-space: nowrap;
    }
    table.month thead th {
      font-size: 0.8em;
      text-transform: uppercase;
      color: var(--secondary-text-color);
      font-weight: 500;
    }
    table.month tbody th {
      text-align: start;
      font-weight: 600;
    }
    table.month .wd {
      font-weight: 400;
      color: var(--secondary-text-color);
      font-size: 0.85em;
    }
    table.month .hijri-col {
      text-align: start;
      color: var(--secondary-text-color);
    }
    table.month small {
      display: block;
      font-size: 0.75em;
      color: var(--secondary-text-color);
    }
    table.month tr.friday {
      background: var(--secondary-background-color);
    }
    table.month tr.today {
      outline: 2px solid var(--primary-color);
      outline-offset: -2px;
    }
    @container (max-width: 420px) {
      table.month .hijri-col {
        display: none;
      }
    }
    .note {
      font-size: 0.75em;
      color: var(--secondary-text-color);
      padding-top: 6px;
    }
  `;function be(){let n=document.querySelector("home-assistant")?.hass;return n?.locale?.language??n?.language??navigator.language}customElements.get("muslim-calendar-card")||customElements.define("muslim-calendar-card",H);customElements.get("prayer-horizon-card")||customElements.define("prayer-horizon-card",class extends H{});window.customCards=window.customCards||[];window.customCards.some(n=>n.type==="muslim-calendar-card")||window.customCards.push({type:"muslim-calendar-card",name:"Muslim Calendar",get description(){return g(be(),"description")},preview:!0,documentationURL:"https://github.com/lunarok/muslim_calendar"});export{H as MuslimCalendarCard,W as deviceEntities};
