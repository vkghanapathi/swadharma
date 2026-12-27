/* page-events.js — coming events across the network.
   Events live on the new platform (swadharma_2026), not on the API that
   SW.api talks to, so this page has its own address for it. The feed carries
   only what a trust has published, and only trusts that chose to be listed.
   Each card opens the event's own page on that trust's site. */
(function () {
    "use strict";

    var FEED = "https://swadharma2026-api-332912113546.asia-south1.run.app/api/v1/public/network/events";
    var node = SW.el("evList");
    if (!node) return;

    /* Events whose page is on this site, not on a trust's. Each leaves the
       list by itself once its last day has passed in India. */
    var today = new Date(Date.now() + 330 * 60000).toISOString().slice(0, 10);
    var OWN = [{
        name: "Chandi Homa",
        tagline: "Year-end homa for the benefit of all devotees. 7:00 AM India time.",
        starts_on: "2026-12-29",
        ends_on: "2026-12-29",
        organisation: "Facilitated by Dharma Poshanam",
        venue: "Sree Datta Anjaneya Kshetram, Aluva, Kerala",
        url: "https://swadharmaservices.in/events/chandihoma"
    }].filter(function (e) { return e.ends_on >= today; });

    /* A network event that also has a covering page here: its card leads there. */
    var COVER = { "atyagnishtoma-soma-yaga-2027": "https://swadharmaservices.in/events/atyagnishtoma" };
    function covered(e) { return COVER[e.slug] ? Object.assign({}, e, { url: COVER[e.slug] }) : e; }

    function grid(events) {
        events = events.slice().sort(function (a, b) { return a.starts_on < b.starts_on ? -1 : a.starts_on > b.starts_on ? 1 : 0; });
        return '<div class="dir-grid">' + events.map(card).join("") + "</div>";
    }

    /* A date is a calendar day: written in UTC so that no time zone moves it. */
    function day(ymd) {
        return new Intl.DateTimeFormat("en-IN", { day: "numeric", month: "long", year: "numeric", timeZone: "UTC" })
            .format(new Date(ymd + "T00:00:00Z"));
    }
    function dates(e) {
        return e.starts_on === e.ends_on ? day(e.starts_on) : day(e.starts_on) + " – " + day(e.ends_on);
    }
    function https(url) { return /^https:\/\//.test(url || "") ? url : ""; }

    function card(e) {
        return '<article class="dir-card">' +
            "<h2 class=\"ev-name\">" + SW.esc(e.name) + "</h2>" +
            '<span class="dir-where">' + SW.esc(dates(e)) + "</span>" +
            (e.tagline ? '<p class="dir-note">' + SW.esc(e.tagline) + "</p>" : "") +
            '<div class="dir-meta"><span>' + SW.esc(e.organisation) + "</span>" +
            (e.venue ? "<span>" + SW.esc(e.venue) + "</span>" : "") + "</div>" +
            (https(e.url) ? '<div class="dir-act"><a class="dir-link" href="' + SW.esc(e.url) + '" aria-label="' + SW.esc("Details of " + e.name) + '">Details →</a></div>' : "") +
            "</article>";
    }

    fetch(FEED, { headers: { Accept: "application/json" } }).then(function (r) {
        if (!r.ok) throw new Error("HTTP " + r.status);
        return r.json();
    }).then(function (body) {
        var events = OWN.concat(body.data.events.map(covered));
        node.innerHTML = events.length
            ? grid(events)
            : '<div class="dir-state"><b>No events announced yet</b>Events appear here when a temple or trust announces them.</div>';
    }).catch(function () {
        node.innerHTML = (OWN.length ? grid(OWN) : "") +
            '<div class="dir-state">' + (OWN.length ? "Other events" : "Events") + " are unavailable just now. Please try again later.</div>";
    });
})();
