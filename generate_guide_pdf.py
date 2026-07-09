import sys
import os
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.lib import colors
from reportlab.lib.units import inch

def build_pdf(filename="GearUp_Video_Recording_Guide.pdf"):
    # Target file path
    doc = SimpleDocTemplate(
        filename,
        pagesize=letter,
        rightMargin=45,
        leftMargin=45,
        topMargin=45,
        bottomMargin=45
    )

    styles = getSampleStyleSheet()
    
    # Custom Styles
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=24,
        leading=28,
        textColor=colors.HexColor('#1E293B'), # Sleek Dark Slate
        spaceAfter=15
    )
    
    subtitle_style = ParagraphStyle(
        'DocSubtitle',
        parent=styles['Normal'],
        fontName='Helvetica-Oblique',
        fontSize=12,
        leading=16,
        textColor=colors.HexColor('#475569'),
        spaceAfter=25
    )

    heading2_style = ParagraphStyle(
        'SecHeader',
        parent=styles['Heading2'],
        fontName='Helvetica-Bold',
        fontSize=14,
        leading=18,
        textColor=colors.HexColor('#0F766E'), # Teal Accent
        spaceBefore=12,
        spaceAfter=8,
        keepWithNext=True
    )
    
    body_style = ParagraphStyle(
        'BodyTextCustom',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=10.5,
        leading=15,
        textColor=colors.HexColor('#334155'),
        spaceAfter=10
    )

    bold_body_style = ParagraphStyle(
        'BoldBodyTextCustom',
        parent=body_style,
        fontName='Helvetica-Bold'
    )

    italic_body_style = ParagraphStyle(
        'ItalicBodyTextCustom',
        parent=body_style,
        fontName='Helvetica-Oblique'
    )

    code_style = ParagraphStyle(
        'CodeStyle',
        parent=styles['Code'],
        fontName='Courier',
        fontSize=9,
        leading=12,
        textColor=colors.HexColor('#0F172A'),
        backColor=colors.HexColor('#F8FAFC'),
        borderColor=colors.HexColor('#E2E8F0'),
        borderWidth=0.5,
        borderPadding=6,
        spaceAfter=12
    )

    story = []

    # Title & Header
    story.append(Paragraph("GearUp 🏋️ — Video Presentation & Demo Guide", title_style))
    story.append(Paragraph("A Step-by-Step Script and Setup Guide for Recording your 3-5 Minute Backend API Walkthrough", subtitle_style))
    story.append(Spacer(1, 10))

    # General Prep Section
    story.append(Paragraph("1. Pre-Recording Preparation", heading2_style))
    story.append(Paragraph("Before you click record, make sure you have set up the following:", body_style))
    
    prep_items = [
        "<b>Screen Setup:</b> Split your screen. Left side: VS Code showing project files. Right side: Postman or Thunder Client.",
        "<b>Running Backend Server:</b> Open a terminal in your workspace and ensure the server is active on port 5001: <code>npm run dev</code>",
        "<b>Stripe Webhook Listener:</b> Run this command in a separate terminal window: <code>stripe listen --forward-to localhost:5001/api/payments/webhook</code>. This prints events as they arrive.",
        "<b>Sample Credentials:</b> Keep these handy for the roles demo:<br/>"
        "&nbsp;&nbsp;• <b>Admin:</b> admin@gearup.com / Admin@123<br/>"
        "&nbsp;&nbsp;• <b>Provider:</b> provider@gearup.com / Provider@123<br/>"
        "&nbsp;&nbsp;• <b>Customer:</b> customer@gearup.com / Customer@123"
    ]
    
    for item in prep_items:
        story.append(Paragraph(f"• {item}", body_style))
        story.append(Spacer(1, 4))
        
    story.append(Spacer(1, 10))

    # Presentation Script / Breakdown Table
    story.append(Paragraph("2. Video Breakdown & Script (Time-Boxed)", heading2_style))
    story.append(Paragraph("Use this timeline to ensure you hit all criteria within 3 to 5 minutes.", body_style))

    # Table Layout for Script
    data = [
        [Paragraph("<b>Time</b>", bold_body_style), Paragraph("<b>Action (What to show on screen)</b>", bold_body_style), Paragraph("<b>Speech (What to say)</b>", bold_body_style)],
        
        [
            Paragraph("0:00 - 0:45", body_style),
            Paragraph("Show VS Code (<code>app.ts</code>, folder structure) and API list in README.", body_style),
            Paragraph('"Hi, today I am presenting the backend API for GearUp, an instant rental platform for sports and outdoor gear. Built with Node.js, Express, TypeScript, and Prisma ORM using PostgreSQL. Request validation is handled via Zod, payments are handled using Stripe, and roles are managed with JWT authentication."', body_style)
        ],
        
        [
            Paragraph("0:45 - 2:00", body_style),
            Paragraph("<b>Role 1: Customer Demo</b><br/>1. Run <code>POST /api/auth/register</code> (body: email/password).<br/>2. Run <code>POST /api/auth/login</code>.<br/>3. Copy token, paste into Authorization Bearer token header.<br/>4. Call <code>GET /api/auth/me</code>.<br/>5. Call <code>GET /api/gear</code> to browse.", body_style),
            Paragraph('"Let\'s begin with the Customer role. First, I register a new customer account, and log in to retrieve our JSON Web Token (JWT). We place this token in our Request Headers as an Authorization Bearer token. Calling /me confirms we are authenticated as John Doe. Then, we fetch the available gear inventory."', body_style)
        ],
        
        [
            Paragraph("2:00 - 2:45", body_style),
            Paragraph("1. Create a Rental Order using <code>POST /api/rentals</code> (with dates and gear items).<br/>2. Log in as Provider (<code>provider@gearup.com</code>).<br/>3. Get orders using <code>GET /api/provider/orders</code>.<br/>4. Accept order: <code>PATCH /orders/:id</code> status CONFIRMED.", body_style),
            Paragraph('"Now, let\'s place a rental order for a Mountain Bike. The order is placed in a PLACED state. Next, we log in as the Provider, retrieve the pending order, and update its status to CONFIRMED. The order must be confirmed by the owner of the equipment before payment can happen."', body_style)
        ],
        
        [
            Paragraph("2:45 - 3:45", body_style),
            Paragraph("<b>Role 2: Provider & Payments Flow</b><br/>1. Log back as Customer.<br/>2. Create checkout: <code>POST /api/payments/create</code>.<br/>3. Switch to Stripe terminal to show webhook receiving event. Order auto-moves to PAID.", body_style),
            Paragraph('"With the order confirmed, the customer generates a Stripe Checkout Session. The Stripe CLI forwards the webhook event to our local server upon completion. The backend handles this event in the webhook controller, automatically updating the order status to PAID."', body_style)
        ],

        [
            Paragraph("3:45 - 4:15", body_style),
            Paragraph("1. Log back as Provider.<br/>2. Move status to PICKED_UP then RETURNED.<br/>3. Log as Customer. Submit <code>POST /api/reviews</code>.", body_style),
            Paragraph('"After the customer rents the gear, the provider marks the item as PICKED_UP, and later as RETURNED. Now that the equipment is returned safely, the customer is allowed to leave a review, which we can submit successfully."', body_style)
        ],

        [
            Paragraph("4:15 - 4:45", body_style),
            Paragraph("<b>Role 3: Admin & Validation</b><br/>1. Log as Admin.<br/>2. Call <code>GET /api/admin/users</code>.<br/>3. Block user: <code>PATCH /api/admin/users/:id</code> status SUSPENDED.<br/>4. Call invalid route to trigger 400 Bad Request error.", body_style),
            Paragraph('"Finally, the Admin dashboard. Admins can view and suspend users. Here is validation in action: if a suspended user attempts an action, or we pass invalid body parameters, Zod interceptors immediately throw a structured 400 error indicating the missing fields."', body_style)
        ],

        [
            Paragraph("4:45 - 5:00", body_style),
            Paragraph("Highlight Stripe raw body handler or AirPlay port conflict.", body_style),
            Paragraph('"A major technical challenge was handling the raw request body for Stripe signatures while Express global middleware parsed json. I solved this by registering the webhook route before express.json() parser. Thank you!"', body_style)
        ]
    ]

    t = Table(data, colWidths=[1.0*inch, 2.8*inch, 3.2*inch])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#0F766E')),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white),
        ('ALIGN', (0,0), (-1,-1), 'LEFT'),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 8),
        ('TOPPADDING', (0,0), (-1,-1), 8),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#CBD5E1')),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor('#F8FAFC')])
    ]))
    
    story.append(t)
    story.append(Spacer(1, 15))
    story.append(PageBreak())

    # Deep-dive on Key Features & Explanations
    story.append(Paragraph("3. Highlighted Technical Challenges & Solutions", heading2_style))
    story.append(Paragraph("Choose one of these challenges to explain in detail in your presentation:", bold_body_style))
    
    story.append(Paragraph("<b>Option A: Handling Raw Body for Stripe Signatures (Recommended)</b>", bold_body_style))
    story.append(Paragraph("• <i>The Problem:</i> Stripe webhooks require the exact raw payload from the incoming request to verify the signature. However, Express usually runs <code>express.json()</code> parser globally, which parses the stream into a JSON object, destroying the raw buffer.<br/>"
                           "• <i>The Solution:</i> In <code>app.ts</code>, we register the webhook route <i>before</i> the global JSON parser middleware and use <code>express.raw({ type: 'application/json' })</code> to fetch the buffer correctly.", body_style))
    story.append(Paragraph("Code Reference:", italic_body_style))
    story.append(Paragraph("app.post(\"/api/payments/webhook\", express.raw({ type: \"application/json\" }), stripeWebhook);", code_style))

    story.append(Spacer(1, 10))
    story.append(Paragraph("<b>Option B: AirPlay Port 5000 Conflict on macOS</b>", bold_body_style))
    story.append(Paragraph("• <i>The Problem:</i> When launching node servers on macOS, port 5000 is occupied by <code>ControlCenter</code> (AirPlay Receiver), throwing a cryptic <code>EADDRINUSE</code> error.<br/>"
                           "• <i>The Solution:</i> Configure the environment variable <code>PORT=5001</code> to run the dev server without system-level conflict, updating Stripe webhook listen command to forward events correctly to port 5001.", body_style))

    story.append(Spacer(1, 15))
    story.append(Paragraph("4. Quick Troubleshooting & Checks", heading2_style))
    story.append(Paragraph("• <b>Stripe Session returns undefined ID:</b> Make sure you are using <code>sessionId</code> instead of <code>id</code> when looking at the response object (e.g. <code>res.data.data.sessionId</code>).<br/>"
                           "• <b>Prisma Database out of sync:</b> run <code>npx prisma db push</code> to ensure Neon PostgreSQL matches schema definitions.", body_style))
    
    story.append(Spacer(1, 20))
    story.append(Paragraph("Best of luck with your recording! Let me know if you need to review any code blocks or have other questions.", italic_body_style))

    doc.build(story)
    print(f"PDF built successfully: {filename}")

if __name__ == "__main__":
    build_pdf()
