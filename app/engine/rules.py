"""Configurable rules for the local engine. Edit these tables to tune the analysis."""

# (name, regex, kind)  kind: project | feature
REQUIREMENTS = [
    ("E-commerce store", r"e-?commerce(?:\s+(?:web ?site|site|store|shop))?|online\s+(?:store|shop)", "project"),
    ("Landing page", r"landing\s+page", "project"),
    ("Mobile app", r"(?:mobile|android|ios|iphone)\s+app(?:lication)?", "project"),
    ("Web app", r"web\s*app(?:lication)?|web\s+portal", "project"),
    ("Website", r"web\s?sites?|(?<![-\w])site(?![-\w])", "project"),
    ("App", r"(?<![-\w])app(?:lication)?(?![-\w])", "project"),
    ("Contact form", r"contact(?:\s+us)?\s+form", "feature"),
    ("Contact page", r"contact(?:\s+us)?\s+page", "feature"),
    ("About page", r"about(?:\s+us)?\s+page", "feature"),
    ("User login and accounts", r"log[- ]?in|sign[- ]?(?:in|up)|user\s+accounts?|authentication|registration", "feature"),
    ("Online payments", r"(?:card|online|upi)\s+payments?|payment\s+(?:gateway|option|system)s?|payments?\b|checkout", "feature"),
    ("Shopping cart", r"(?:shopping\s+)?cart\b", "feature"),
    ("Product catalogue", r"(?:\d+\s+)?products?(?:\s+(?:catalog(?:ue)?|listings?|pages?))?\b", "feature"),
    ("Booking system", r"(?:online\s+)?(?:booking|reservation|appointment)s?(?:\s+(?:system|form|feature|page))?", "feature"),
    ("Blog", r"\bblog\b", "feature"),
    ("Gallery", r"(?:photo\s+|image\s+)?gallery|portfolio(?:\s+section)?", "feature"),
    ("Admin panel", r"admin\s+(?:panel|dashboard|area|page)", "feature"),
    ("Dashboard", r"\bdashboard\b", "feature"),
    ("Search", r"search(?:\s+(?:bar|feature|option|function(?:ality)?))?\b", "feature"),
    ("Chat", r"(?:live\s+)?chat(?:bot)?\b|messaging\s+feature", "feature"),
    ("Newsletter signup", r"newsletter(?:\s+(?:signup|subscription))?", "feature"),
    ("Map / location", r"google\s+maps?|location\s+map|\bmap\b", "feature"),
    ("WhatsApp integration", r"whatsapp\s+(?:button|integration|chat|link)", "feature"),
    ("Social media links", r"social\s+(?:media\s+)?(?:links?|icons?|buttons?)", "feature"),
    ("Push / email notifications", r"(?:push|email|sms)?\s*notifications?", "feature"),
    ("SEO", r"\bSEO\b|search\s+engine\s+optimi[sz]ation", "feature"),
    ("Mobile-responsive layout", r"(?:mobile[- ])?responsive(?:\s+design)?|mobile[- ]friendly", "feature"),
    ("Multi-language support", r"multi[- ]?(?:language|lingual)", "feature"),
    ("Logo design", r"logo\s+design|(?:design|create|make)\s+(?:a\s+|our\s+|the\s+)?(?:new\s+)?logo", "feature"),
]

# word regex -> (area, question, category, risk title, why, severity score)
_STYLE = ("design", "When you say “{q}”, could you share two or three examples whose look you like?",
          "Design ambiguity", "Vague style: “{q}”",
          "Taste is subjective. Without references the first design round is likely to miss and cause rework.", 5)
_TIME = ("timeline", "You mentioned “{q}”. What exact date do you need this by, and is it fixed?",
         "Timeline", "Unclear deadline: “{q}”",
         "“{q}” gives no date. Work cannot be planned or priced, and each side may expect a different timeline.", 8)
_QUALITY = ("quality", "What would “{q}” look like in practice? How will we know it has been met?",
            "Scope", "Undefined expectation: “{q}”",
            "There is no way to test this wording, so completion can be disputed.", 4)
_OPEN = ("scope", "You wrote “{q}”. Could you list everything that this should include?",
         "Scope", "Open-ended scope: “{q}”",
         "Open-ended wording lets the work grow without the price or deadline changing.", 7)

VAGUE = [
    (r"modern|attractive|beautiful|professional|clean|simple|nice|cool|premium|elegant|sleek|catchy|stylish|minimal(?:ist)?|good[- ]looking|eye[- ]catching", _STYLE),
    (r"as soon as possible|asap|quickly|quick|urgent(?:ly)?|soon|no rush|whenever you can|fast(?!\s*(?:load|and\s+secure))", _TIME),
    (r"user[- ]friendly|easy to use|fast[- ]loading|loads? fast|secure|scalable|robust|best|high[- ]quality|good|smooth|interactive", _QUALITY),
    (r"etc\.?|and so on|and more|something like|stuff|everything|all (?:the )?features|some (?:features|pages)|similar things", _OPEN),
    (r"(?-i:like\s+[A-Z][\w.]*(?:\s+for\s+\w+)?)", (
        "scope", "When you say “{q}”, which specific features of it do you want?",
        "Scope", "Comparison used as specification: “{q}”",
        "Large products have hundreds of features. A comparison does not say which ones are in scope.", 7)),
]

HEDGE = r"\b(?:maybe|might|may|possibly|perhaps|if possible|not sure|unsure|thinking (?:of|about)|probably|optional(?:ly)?|later|eventually|could|consider(?:ing)?|or)\b"
NEGATION = r"(?:\b(?:no|without|skip|exclude)\b|\b(?:don't|do not|doesn't|does not|won't|will not)\s+(?:need|want|require|include|add)\b)"
NOT_EXISTING = r"\b(?:don't have|do not have|doesn't have|have no|has no)\b"
EXISTING = r"\b(?:current|existing|old|already have|previous)\b"
REQUEST = r"\b(?:build|need(?:s|ed)?|want(?:s|ed)?|create|make|design|develop|add|include(?:s)?|with|should|must|require(?:s|d)?|looking for|set ?up|redesign|please|can you|could you|would like|we'd like|i'd like|also|plus|sell)\b"
# generic "should / must / need to <do something>" statements not covered by REQUIREMENTS
GENERIC = r"\b(?:should|must|needs? to|has to|have to|want(?:s)? (?:users|customers|visitors) to)\s+(?:be able to\s+)?(?!be\b)[a-z].{3,}"

# Expected brief fields. present: regex meaning the client supplied it.
# when: None (always) | "web" | "project" | a requirement name
FIELDS = [
    dict(key="pages", label="Number of pages or screens", when="project",
         present=r"\b(?:\d+|one|two|three|four|five|six|seven|eight|nine|ten|single)[- ](?:web ?)?(?:pages?|screens?)\b",
         category="Scope", severity=8, priority="P1",
         question="How many pages or screens do you expect, for example Home, About, Services and Contact?",
         why="Size drives effort and price. The same message could mean a very small or a very large project.",
         assume="The project has about 5 pages or screens."),
    dict(key="deadline", label="Deadline (a concrete date)", when=None,
         present=r"\b(?:by|before|until|deadline(?: is)?|due(?: on)?|launch(?: on| by)?)\s+(?:the\s+)?(?:\d{1,2}(?:st|nd|rd|th)?\b|(?-i:[A-Z][a-z]+)|next\s+\w+|end of\s+\w+|tomorrow)|\b(?:in|within)\s+(?:\d+|a|one|two|three|four|six)\s+(?:days?|weeks?|months?)\b|\b\d{1,2}[/-]\d{1,2}(?:[/-]\d{2,4})?\b",
         category="Timeline", severity=8, priority="P1",
         question="What date do you need this to be live by, and is that date fixed?",
         why="Without a date the work cannot be scheduled or priced.",
         assume="There is no fixed launch date."),
    dict(key="budget", label="Budget", when=None,
         present=r"(?:₹|\$|€|£|\brs\.?|\binr\b|\busd\b)\s?\d[\d,.]*\s?(?:k|lakh)?|\b\d[\d,.]*\s?(?:rupees|dollars|inr|usd)\b|\bbudget\s+(?:is|of|:)\s*(?:around\s+|about\s+)?\d[\d,.]*\s?(?:k|lakh)?",
         category="Budget", severity=6, priority="P1",
         question="Do you have a budget or a range in mind for this project?",
         why="Without a budget you may propose a solution the client cannot afford, or undersell the work.",
         assume="Budget is to be agreed after the scope is confirmed."),
    dict(key="content", label="Content: text, images, logo", when="project",
         present=r"\b(?:content|text|copy|photos?|images?|logo)\b[^.!?\n]{0,40}\b(?:ready|provided?|send|share|supply)\b|\b(?:we|i)(?:'ll| will| can)?\s+(?:provide|send|share|supply|have)\b[^.!?\n]{0,40}\b(?:content|text|copy|photos?|images?|logo)\b",
         category="Content dependency", severity=5, priority="P2",
         question="Will you provide the text, images and logo, or should they be created?",
         why="Nobody has said who supplies the content. Late content is a common cause of schedule slips.",
         assume="The client will provide all text, images and the logo."),
    dict(key="design", label="Design references", when="project",
         present=r"https?://\S+|\bfigma\b|\bmock[- ]?ups?\b|\bwireframes?\b|\breference (?:site|design|link)s?\b|\bbrand (?:guidelines|colou?rs)\b",
         category="Design ambiguity", severity=5, priority="P2",
         question="Do you have brand colours, a logo, or example sites whose design you like?",
         why="Without references the designer has to guess the client's taste.",
         assume="The developer chooses the visual style."),
    dict(key="audience", label="Target audience", when="project",
         present=r"\b(?:target (?:audience|users|customers)|our (?:customers|users|audience) (?:are|is)|aimed at|meant for)\b",
         category="Scope", severity=3, priority="P3",
         question="Who is the main audience, and what should they be able to do first?",
         why="Audience affects structure, wording and priorities.",
         assume="The audience is the client's general customers."),
    dict(key="hosting", label="Hosting and domain", when="web",
         present=r"\b(?:hosting|hosted|domain)\b",
         category="Integration", severity=3, priority="P3",
         question="Do you already have a domain name and hosting?",
         why="Hosting and domain setup affect cost, access and the launch date.",
         assume="The client will buy and manage the domain and hosting."),
    dict(key="form", label="Contact form fields and destination", when="Contact form",
         present=r"\bform\b[^.!?\n]{0,60}\b(?:fields?|email(?:s|ed)? to|send(?:s)? to|collect)\b",
         category="Integration", severity=4, priority="P2",
         question="What should the contact form collect, and where should submissions be sent?",
         why="Delivering form submissions needs an email service or storage that has not been specified.",
         assume="The form collects name, email and message, and emails them to the client."),
    dict(key="provider", label="Payment provider", when="Online payments",
         present=r"\b(?:razorpay|stripe|paypal|paytm|phonepe|cashfree|payu)\b",
         category="Integration", severity=8, priority="P1",
         question="Which payment provider and methods do you want, and do you already have a merchant account?",
         why="Payment setup needs provider approval and testing, which can delay the launch.",
         assume="The client will open the payment provider account."),
    dict(key="platforms", label="Target platforms (Android / iOS)", when="Mobile app",
         present=r"\b(?:android|ios|iphone)\b",
         category="Scope", severity=8, priority="P1",
         question="Should the app run on Android, iOS or both?",
         why="Each extra platform adds build and testing effort.",
         assume="The app is for Android only."),
    dict(key="revisions", label="Revision limits and approval", when="project",
         present=r"\b(?:revisions?|rounds? of (?:changes|feedback)|sign[- ]?off)\b",
         category="Scope", severity=3, priority="P3",
         question="Who approves the work, and how many rounds of revisions do you expect?",
         why="Unlimited revisions let the project run on indefinitely.",
         assume="Two rounds of revisions are included."),
]

URGENT = r"\b(?:by\s+(?:mon|tues|wednes|thurs|fri|satur|sun)day|asap|as soon as possible|urgent(?:ly)?|quickly|by tomorrow|immediately)\b"
RELAXED = r"\b(?:no rush|no hurry|whenever(?: you can)?|take your time|not urgent|no deadline)\b"
