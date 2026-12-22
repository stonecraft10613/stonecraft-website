/* Remembers how a visitor arrived (this browser tab only) so the consultation
   form can include it with the lead. A new ad/campaign click replaces it. */
(function () {
  try {
    var q = new URLSearchParams(location.search);
    var paid = q.has('gclid') || q.has('gbraid') || q.has('wbraid');
    var tagged = paid || q.has('utm_source') || q.has('utm_campaign');
    if (!tagged && sessionStorage.getItem('sc_src')) return;
    var ref = '';
    try { ref = new URL(document.referrer).hostname.replace(/^www\./, ''); } catch (e) {}
    if (ref === location.hostname.replace(/^www\./, '')) ref = '';
    var source = q.get('utm_source');
    if (source && q.get('utm_medium')) source += ' / ' + q.get('utm_medium');
    if (!source) source = paid ? 'Google Ads' : (ref || 'Direct');
    var id = q.get('gad_campaignid');
    sessionStorage.setItem('sc_src', JSON.stringify({
      lead_source: source.slice(0, 100),
      campaign: (q.get('utm_campaign') || (id ? 'Google Ads campaign ID ' + id : 'None')).slice(0, 100),
      landing_page: location.pathname.slice(0, 200)
    }));
  } catch (e) {}
})();
