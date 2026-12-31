// Counts two kinds of lead for the ads: a tap on our text number, and a call booked in the homepage calendar.
// A booked call also counts as a Facebook lead.
// Form requests are counted when the thank-you page loads, so don't count them here.
(() => {
  const count = (label) => window.gtag && gtag('event', 'conversion', { send_to: 'AW-18649285291/' + label });
  document.addEventListener('click', (e) => {
    const a = e.target.closest && e.target.closest('a[href^="sms:+14173223743"]');
    if (a) count('OC_FCP6AzdkdEKuF1rxF');
  }, true);
  addEventListener('message', (e) => {
    if (e.origin === 'https://calendly.com' && e.data && e.data.event === 'calendly.event_scheduled') {
      count('OcCDCIGBzdkdEKuF1rxF');
      if (window.fbq) fbq('track', 'Lead', { content_name: 'booked-call' });
    }
  });
})();
