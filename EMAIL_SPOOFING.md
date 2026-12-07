# Email Spoofing Techniques Specification

**Document Version:** 1.0  
**Last Updated:** January 2025  
**Status:** Specification Complete

---

## Overview

Email spoofing is the practice of forging email headers to make messages appear from a different sender. For phishing simulations, understanding and implementing various spoofing techniques is essential for realistic training scenarios.

## Purpose

Enable PhishYou to create realistic phishing simulations that:
- Test user ability to detect spoofed emails
- Educate about various spoofing techniques
- Demonstrate real-world attack vectors
- Stay within ethical and legal boundaries

---

## Email Authentication Technologies

### SPF (Sender Policy Framework)

**What it is:**
- DNS record listing authorized mail servers for a domain
- Receiving server checks if sending IP is authorized

**How it works:**
```
example.com    TXT    "v=spf1 ip4:192.168.1.0/24 include:sendgrid.net -all"
```

**SPF Results:**
- `Pass`: Sender IP authorized
- `Fail`: Sender IP not authorized
- `SoftFail`: Probably not authorized (treat with suspicion)
- `Neutral`: No policy or inconclusive
- `None`: No SPF record found

**Implications for Simulations:**
- Must send from authorized IPs (SendGrid, etc.)
- Cannot truly spoof domain with strict SPF
- Display name spoofing remains effective

### DKIM (DomainKeys Identified Mail)

**What it is:**
- Cryptographic signature in email headers
- Proves email hasn't been modified in transit
- Signs specific headers and body

**How it works:**
```
DKIM-Signature: v=1; a=rsa-sha256; d=example.com; s=selector1;
    h=from:to:subject:date;
    bh=base64_body_hash;
    b=base64_signature;
```

**DKIM Results:**
- `Pass`: Signature valid, email unmodified
- `Fail`: Signature invalid or email modified
- `None`: No DKIM signature present

**Implications for Simulations:**
- Must use authenticated sending service
- Cannot spoof "From" domain in DKIM signature
- Display name spoofing still possible

### DMARC (Domain-based Message Authentication)

**What it is:**
- Policy that uses SPF and DKIM results
- Instructs receiving servers what to do with failures
- Provides reporting mechanism

**How it works:**
```
_dmarc.example.com    TXT    "v=DMARC1; p=reject; rua=mailto:dmarc@example.com"
```

**Policies:**
- `p=none`: Monitor only, don't block
- `p=quarantine`: Send to spam folder
- `p=reject`: Reject the email entirely

**Alignment Requirements:**
- SPF alignment: envelope sender matches From header
- DKIM alignment: DKIM domain matches From header
- Either SPF or DKIM must align and pass

**Implications for Simulations:**
- Cannot spoof domains with strict DMARC (p=reject)
- Must work around DMARC for realistic simulations
- Need alternative approaches for high-security domains

---

## Spoofing Techniques for Simulations

### 1. Display Name Spoofing (Most Common)

**Technique:**
Change the display name while keeping email address legitimate.

**Example:**
```
From: "CEO John Smith <ceo@legitimate-company.com>" <phishyou-sim@sendgrid.net>
```

**How it appears:**
- Email client shows: "CEO John Smith <ceo@legitimate-company.com>"
- Actual sender: phishyou-sim@sendgrid.net
- Many users only see display name

**Effectiveness:**
- ⭐⭐⭐⭐⭐ (5/5) - Highly effective
- Bypasses all authentication (legitimate sender)
- Fools users who don't check actual address
- Realistic (used in real attacks)

**Implementation:**
```python
from_header = f'"{display_name}" <{actual_sender_email}>'

# Examples:
# "IT Support <helpdesk@company.com>" <simulation@phishyou.com>
# "HR Department" <simulation@phishyou.com>
# "CEO Sarah Johnson" <simulation@phishyou.com>
```

**Detection Indicators:**
- Display name doesn't match actual email domain
- Email address in angle brackets is different
- Sender domain is external

### 2. Similar Domain Spoofing (Typosquatting)

**Technique:**
Register domain similar to target organization.

**Examples:**
```
Real:       company.com
Spoofed:    cornpany.com    (m → rn)
            company.co      (missing m)
            companyinc.com  (added word)
            company-secure.com  (added hyphen)
            conpany.com     (transposition)
```

**Character Substitutions:**
- `rn` → `m` (classic: microsoft → microsrft)
- `vv` → `w`
- `l` → `i` or `1` (lowercase L vs i/one)
- `0` → `O` (zero vs letter O)

**Effectiveness:**
- ⭐⭐⭐⭐ (4/5) - Very effective
- Legitimate domain with valid SPF/DKIM/DMARC
- Visually similar to real domain
- Used extensively in real attacks

**Implementation:**
```python
def generate_similar_domains(original_domain):
    """
    Generate typosquatting domain variations.
    """
    base, tld = original_domain.split('.')
    
    variations = [
        # Character substitution
        base.replace('m', 'rn'),
        base.replace('w', 'vv'),
        
        # Missing character
        base[:-1] + tld,  # Drop last char
        
        # Extra character
        base + 'inc',
        base + 'corp',
        base + 'secure',
        
        # Hyphenation
        base[:len(base)//2] + '-' + base[len(base)//2:],
        
        # TLD variation
        f"{base}.co",
        f"{base}.net",
        f"{base}.org",
    ]
    
    return [v for v in variations if is_available(v)]
```

**Detection Indicators:**
- Domain doesn't exactly match expected
- Unusual TLD for organization
- Recently registered domain
- No SSL certificate or cheap cert

### 3. Subdomain Spoofing

**Technique:**
Use legitimate-looking subdomain of your simulation domain.

**Examples:**
```
Real:           secure.company.com
Spoofed:        company.com.phishing-sim.net
                secure-company.com.phishyou.training
                company-secure.phishyou.training
```

**How it fools users:**
```
company.com.malicious.net
         ↑
Users see this part first
```

**Effectiveness:**
- ⭐⭐⭐ (3/5) - Moderately effective
- Fools users who skim URLs
- Less effective than typosquatting
- Good for training URL scrutiny

**Implementation:**
```python
def create_subdomain_spoof(target_domain, sim_base_domain):
    """
    Create subdomain that includes target domain name.
    """
    # Remove TLD from target
    target_base = target_domain.split('.')[0]
    
    return f"{target_base}.{sim_base_domain}"
    # Example: "microsoft.phishyou-training.com"
```

**Detection Indicators:**
- Base domain is not the target organization
- Reading right-to-left reveals true domain
- SSL certificate for wrong domain

### 4. Homograph/IDN Spoofing

**Technique:**
Use international characters that look identical to ASCII.

**Examples:**
```
Real:    example.com
Spoofed: еxample.com  (e is Cyrillic е, U+0435)
         ехаmplе.com  (e, x, a, e are Cyrillic)
         examp1e.com  (l is number 1)
```

**Character Lookalikes:**
```
ASCII → Lookalike
a → à, á, ă, α (various Unicode)
e → е, é, ë (Cyrillic e, accented)
i → і, í, ï (Cyrillic i, accented)
o → о, ó, ö (Cyrillic o, accented)
p → р (Cyrillic r)
c → с (Cyrillic s)
```

**Effectiveness:**
- ⭐⭐⭐⭐ (4/5) - Very effective when possible
- Visually identical in many fonts
- Modern browsers show warnings
- Advanced technique

**Implementation:**
```python
def create_homograph_domain(domain):
    """
    Create homograph attack domain using Unicode lookalikes.
    """
    lookalikes = {
        'a': 'а',  # Cyrillic a
        'e': 'е',  # Cyrillic e
        'o': 'о',  # Cyrillic o
        'p': 'р',  # Cyrillic r
        'c': 'с',  # Cyrillic s
        'x': 'х',  # Cyrillic h
    }
    
    # Replace 1-2 characters with lookalikes
    domain_chars = list(domain)
    for i, char in enumerate(domain_chars):
        if char.lower() in lookalikes and random.random() < 0.5:
            domain_chars[i] = lookalikes[char.lower()]
    
    return ''.join(domain_chars)
```

**Detection Indicators:**
- Browser IDN warning
- Copy-paste reveals different characters
- Punycode in URL bar (xn--)
- SSL certificate mismatch

### 5. Reply-To Spoofing

**Technique:**
Set Reply-To header to different address than From header.

**Example:**
```
From: legitimate-service@company.com
Reply-To: attacker@malicious.com
```

**How it works:**
- Email appears from legitimate address
- User clicks Reply
- Reply goes to attacker address
- User may not notice Reply-To change

**Effectiveness:**
- ⭐⭐⭐ (3/5) - Moderately effective
- Fools users who reply without checking
- Legitimate for forwarding/delegation
- Good training for reply hygiene

**Implementation:**
```python
# SendGrid example
message = Mail(
    from_email='simulation@phishyou.com',
    to_emails=user_email,
    subject='Re: Your request',
    html_content=body
)
message.reply_to = 'attacker-simulation@phishyou.com'
```

**Detection Indicators:**
- Reply-To differs from From
- Different domain in Reply-To
- Unexpected Reply-To address

### 6. Email Client Display Manipulation

**Technique:**
Craft emails to exploit specific email client rendering.

**Example - Outlook:**
```html
<div style="display:none">fake@legitimate.com</div>
<div>attacker@malicious.com</div>
```

**Example - Gmail:**
```
From: "Real Name via Important Service" <attacker@evil.com>
```

**Example - Unicode Tricks:**
```
From: attacker@evil.com (CEO@company.com)
From: CEO@company.com<attacker@evil.com>
From: attacker@evil.com; CEO@company.com
```

**Effectiveness:**
- ⭐⭐⭐ (3/5) - Varies by client
- Client-specific vulnerabilities
- May be patched quickly
- Demonstrates importance of updates

**Implementation:**
Requires testing on target email clients.

### 7. Compromised Display Name Attack

**Technique:**
Use actual compromised account with attacker display name.

**Simulation Alternative:**
Use legitimate PhishYou account with spoofed display name.

**Example:**
```
From: "IT Security Team" <user.real.account@company.com>
```

**Effectiveness:**
- ⭐⭐⭐⭐⭐ (5/5) - Extremely effective
- Passes all authentication
- Internal email appears completely legitimate
- Realistic attack vector

**Implementation (Simulation):**
```python
# Use organization's authorized sending address
# with spoofed display name
from_email = f'"{spoofed_identity}" <authorized-sender@organization.com>'
```

**Detection Indicators:**
- Unusual request from known colleague
- Display name doesn't match typical usage
- Out-of-character message content

---

## Recommended Simulation Strategy

### Level 1: Basic (Entry-Level Users)

**Techniques:**
1. Display name spoofing with obvious external domain
2. Similar domain with clear typo
3. Subdomain spoofing

**Example:**
```
From: "IT Department <helpdesk@company.com>" <no-reply@phishyou-training.com>
Subject: Urgent: Password Reset Required
```

**Learning Objectives:**
- Check actual sender address
- Verify domain carefully
- Recognize external senders

### Level 2: Intermediate (Standard Users)

**Techniques:**
1. Display name spoofing with realistic external domain
2. Subtle typosquatting (rn → m)
3. Reply-To spoofing

**Example:**
```
From: "HR Benefits Team" <benefits@company-hr.net>
Reply-To: verification@company.co
Subject: 2025 Benefits Enrollment Deadline
```

**Learning Objectives:**
- Verify sender domain thoroughly
- Check Reply-To field
- Hover over links before clicking

### Level 3: Advanced (IT/Security Staff)

**Techniques:**
1. Homograph spoofing
2. Unicode display name tricks
3. Compromised account simulation
4. Combined techniques

**Example:**
```
From: "CTO Sarah Chen" <cto@organizаtion.com>  (Cyrillic а)
Reply-To: operations@organization.co
Subject: Re: Infrastructure Changes
```

**Learning Objectives:**
- Check for Unicode spoofing
- Verify via alternative channel
- Recognize sophisticated attacks

---

## Implementation in PhishYou

### Configuration Model

```python
class EmailSpoofingConfig:
    """Configuration for email spoofing techniques."""
    
    # Technique selection
    primary_technique: str  # display_name, typosquat, subdomain, homograph
    display_name_spoof: bool
    use_typosquat_domain: bool
    use_homograph: bool
    reply_to_spoof: bool
    
    # Difficulty level
    difficulty: str  # basic, intermediate, advanced
    
    # Organizational domains
    target_domain: str
    simulation_domain: str
    authorized_sender: str
    
    # Safety limits
    max_similarity_score: float  # Don't exceed this similarity to real domain
    require_explicit_warning: bool  # Show simulation warning
    
    def generate_spoofed_headers(self, scenario):
        """Generate email headers for simulation."""
        headers = {}
        
        # From header
        if self.primary_technique == 'display_name':
            headers['From'] = f'"{scenario.spoofed_identity}" <{self.authorized_sender}>'
        
        elif self.primary_technique == 'typosquat':
            typo_domain = generate_typosquat(self.target_domain)
            headers['From'] = f'"{scenario.spoofed_identity}" <{scenario.sender_email}@{typo_domain}>'
        
        elif self.primary_technique == 'subdomain':
            subdomain = f"{self.target_domain}.{self.simulation_domain}"
            headers['From'] = f'"{scenario.spoofed_identity}" <{scenario.sender_email}@{subdomain}>'
        
        # Reply-To
        if self.reply_to_spoof:
            headers['Reply-To'] = f"{scenario.reply_capture_address}"
        
        # Additional headers for realism
        headers['Organization'] = scenario.spoofed_organization
        headers['X-Mailer'] = scenario.mailer_spoof or 'Microsoft Outlook 16.0'
        
        return headers
```

### Scenario Template

```json
{
  "scenario_id": "exec-impersonation-01",
  "name": "Executive Impersonation - Display Name Spoof",
  "difficulty": "intermediate",
  
  "spoofing_config": {
    "technique": "display_name",
    "spoofed_identity": "CEO Jennifer Martinez",
    "spoofed_email_in_display": "ceo@organization.com",
    "actual_sender": "simulation@phishyou.training",
    "reply_to_spoof": true,
    "reply_to_address": "urgent-request@phishyou.training"
  },
  
  "email_content": {
    "subject": "Urgent: Confidential Request",
    "body_template": "exec_impersonation.html",
    "sender_signature": "Jennifer Martinez\nChief Executive Officer\nOrganization Inc."
  },
  
  "detection_indicators": [
    "Display name doesn't match actual email domain",
    "Reply-To address is external",
    "Urgent language creates pressure",
    "Request bypasses normal procedures"
  ],
  
  "learning_points": [
    "Always verify sender's actual email address",
    "Be suspicious of urgent requests from executives",
    "Verify unusual requests via alternate channel",
    "Check Reply-To field before responding"
  ]
}
```

### Safety and Ethics

**Pre-Flight Checks:**
```python
def validate_simulation_safety(config, target_domain):
    """
    Ensure simulation stays within ethical bounds.
    """
    checks = []
    
    # Don't spoof actual protected domains
    if config.simulation_domain == target_domain:
        checks.append({
            'status': 'FAIL',
            'issue': 'Cannot use actual organization domain',
            'severity': 'critical'
        })
    
    # Similarity too high
    similarity = calculate_domain_similarity(config.simulation_domain, target_domain)
    if similarity > config.max_similarity_score:
        checks.append({
            'status': 'WARN',
            'issue': f'Domain similarity too high ({similarity:.2f})',
            'severity': 'medium'
        })
    
    # Check for real company impersonation
    if is_registered_trademark(config.spoofed_identity):
        checks.append({
            'status': 'WARN',
            'issue': 'Impersonating registered trademark',
            'severity': 'medium'
        })
    
    # Ensure simulation markers present
    if not has_simulation_indicator(config):
        checks.append({
            'status': 'FAIL',
            'issue': 'Missing simulation indicator',
            'severity': 'critical'
        })
    
    return {
        'safe_to_proceed': all(c['status'] != 'FAIL' for c in checks),
        'checks': checks
    }
```

**Simulation Markers:**
```python
# Always include subtle simulation markers
simulation_markers = {
    # Email headers
    'X-PhishYou-Simulation': 'true',
    'X-Simulation-ID': simulation_id,
    'X-Campaign-ID': campaign_id,
    
    # Footer disclaimer (can be subtle)
    'footer': 'This is a security awareness simulation. For questions, contact security@organization.com'
}
```

---

## Detection Training

### Teaching Users to Spot Spoofing

**Email Header Analysis:**
```
Teach users to view full headers:
- Outlook: File → Properties → Internet Headers
- Gmail: Show original
- Mac Mail: View → Message → Raw Source
```

**Key Headers to Check:**
```
From:           Who it claims to be from
Reply-To:       Where replies actually go
Return-Path:    Where bounces go (envelope sender)
Received:       Mail servers that handled it
SPF/DKIM/DMARC: Authentication results
```

**Red Flags Checklist:**
```
□ Display name doesn't match email address
□ Email domain is external/unexpected
□ Reply-To differs from From
□ Domain has typos or extra words
□ Recently registered domain
□ Suspicious TLD (.tk, .ml, .ga, etc.)
□ No DKIM/SPF pass results
□ Unusual urgency or requests
□ Bypasses normal procedures
```

---

## Legal and Compliance

### Acceptable Use
- ✅ Spoofing for authorized security training
- ✅ Using organization's own authorized domains
- ✅ Display name spoofing with clear indicators
- ✅ Typosquatting organization's own brand

### Prohibited Activities
- ❌ Spoofing third-party brands without permission
- ❌ Collecting real credentials
- ❌ Sending phishing simulations without consent
- ❌ Spoofing law enforcement or government
- ❌ Causing reputational harm

### Regulatory Considerations
- CAN-SPAM Act compliance
- GDPR data processing consent
- Industry-specific regulations (HIPAA, etc.)
- Organizational IT policies

---

## Monitoring and Analytics

### Spoofing Effectiveness Metrics

```json
{
  "campaign_id": "camp-123",
  "spoofing_technique": "display_name",
  
  "effectiveness": {
    "total_recipients": 500,
    "opened_email": 350,
    "clicked_link": 75,
    "entered_credentials": 25,
    "reported_suspicious": 100
  },
  
  "detection_rates": {
    "noticed_domain_mismatch": 0.28,
    "checked_actual_sender": 0.15,
    "reported_before_clicking": 0.12,
    "reported_after_clicking": 0.08
  },
  
  "technique_comparison": {
    "display_name": {"click_rate": 0.15, "report_rate": 0.20},
    "typosquat": {"click_rate": 0.22, "report_rate": 0.12},
    "subdomain": {"click_rate": 0.18, "report_rate": 0.16}
  }
}
```

---

## Implementation Checklist

- [ ] Email sending service configured (SendGrid, etc.)
- [ ] SPF/DKIM/DMARC records set for simulation domain
- [ ] Typosquatting domains registered (if using)
- [ ] Spoofing techniques library created
- [ ] Safety validation functions implemented
- [ ] Simulation markers included in all emails
- [ ] User training materials prepared
- [ ] Legal review completed
- [ ] Consent process includes spoofing disclosure
- [ ] Reporting system tracks technique effectiveness

---

**Document Status:** ✅ COMPLETE  
**Next Steps:** Configure email authentication and implement spoofing library
