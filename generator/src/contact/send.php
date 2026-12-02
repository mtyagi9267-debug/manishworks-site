<?php
// Enquiry handler for manishworks.com. Sends form submissions to contact@manishworks.com.
// Spam layers: honeypot, required JS timestamp, per-IP rate limit, script/link/keyword filters.
// Blocked submissions get the normal "sent" redirect (so bots learn nothing) and are logged
// one level above public_html in manishworks-spam.log (not reachable from the web).
header('X-Robots-Tag: noindex');
if ($_SERVER['REQUEST_METHOD'] !== 'POST') { header('Location: /contact/'); exit; }

function field($k, $max = 2000) {
  $v = isset($_POST[$k]) ? trim((string)$_POST[$k]) : '';
  $v = str_replace(["\r", "\0"], '', $v);
  return mb_substr($v, 0, $max);
}

$back = field('source', 200);
if (!preg_match('#^/[a-z0-9\-/]*$#', $back)) { $back = '/contact/'; }

$name    = field('name', 120);
$email   = field('email', 160);
$phone   = field('phone', 40);
$company = field('company', 160);
$service = field('service', 120);
$budget  = field('budget', 60);
$message = field('message', 4000);
$ip      = isset($_SERVER['REMOTE_ADDR']) ? $_SERVER['REMOTE_ADDR'] : '0.0.0.0';

function spam_exit($reason, $back) {
  global $name, $email, $phone, $company, $message, $ip;
  $log = dirname(__DIR__, 2) . '/manishworks-spam.log';
  if (@filesize($log) < 2000000) {
    $line = date('Y-m-d H:i:s') . " | $reason | $ip | $name | $email | $phone | $company | "
          . str_replace("\n", ' ', mb_substr($message, 0, 200)) . "\n";
    @file_put_contents($log, $line, FILE_APPEND | LOCK_EX);
  }
  header('Location: ' . $back . '?sent=1#contact');
  exit;
}

// 1. Honeypot must be empty.
if (field('website') !== '') { spam_exit('honeypot', $back); }

// 2. Timestamp is set by mw.js. Bots posting straight to this file send none.
//    Real visitors take at least 4 seconds; pages left open longer than 1 day are rejected too.
$ts  = (int) field('ts', 20);
$age = time() - $ts;
if ($ts <= 0 || $age < 4 || $age > 86400) { spam_exit('timestamp', $back); }

// 3. Max 3 enquiries per IP per hour.
$rl = sys_get_temp_dir() . '/mw_rl_' . md5($ip);
$hits = array_filter((array) @json_decode((string) @file_get_contents($rl), true), function ($t) { return $t > time() - 3600; });
if (count($hits) >= 3) { spam_exit('rate-limit', $back); }
$hits[] = time();
@file_put_contents($rl, json_encode(array_values($hits)), LOCK_EX);

$all = "$name\n$company\n$message";
$lc  = mb_strtolower($all);

// 4. Scripts no real client writes to me in (Russian/Ukrainian, Greek, Chinese, Korean, Japanese, Thai, Armenian, Georgian).
if (preg_match('/[\p{Cyrillic}\p{Greek}\p{Han}\p{Hangul}\p{Hiragana}\p{Katakana}\p{Thai}\p{Armenian}\p{Georgian}]/u', $all)) { spam_exit('script', $back); }

// 5. Bots fill "google" as the company.
if (in_array(mb_strtolower(trim($company)), ['google', 'google.com', 'www.google.com', 'yandex', 'test'], true)) { spam_exit('company', $back); }

// 6. Links: no HTML/BBCode links, no Telegram links, no spammy TLDs, and at most one link in the message.
if (preg_match('/<\s*a[\s>]|\[url|\[link|href\s*=/i', $all)) { spam_exit('html-link', $back); }
if (preg_match('#t\.me/|telegram\.me/#i', $all)) { spam_exit('telegram', $back); }
if (preg_match('#\b[a-z0-9\-]+\.(ru|su|ua|by|kz|cc|xyz|top|click|icu|buzz|cn)\b#i', $lc)) { spam_exit('tld', $back); }
if (preg_match_all('#https?://|www\.#i', $message) > 1) { spam_exit('links', $back); }

// 7. Phrases from SEO/agency pitches, gambling, adult and crypto spam.
$bad = ['price list', 'quote & price', 'quote and price', 'online visibility', 'answer engine optimization',
  'generative engine optimization', 'guest post', 'sponsored post', 'link insertion', 'white label', 'white-label',
  'first page of google', 'page 1 of google', 'hey team', 'hello team', 'dear team', 'hi everyone',
  'casino', 'gambling', 'betting', 'qumar', 'porn', 'xxx', 'shemale', 'escort', 'viagra', 'cialis',
  'crypto', 'bitcoin', 'forex', 'binary option', 'loan offer', 'darknet'];
foreach ($bad as $b) { if (mb_strpos($lc, $b) !== false) { spam_exit('phrase:' . $b, $back); } }

// Normal validation.
if ($name === '' || ($email === '' && $phone === '') || $message === '') {
  header('Location: ' . $back . '?error=1#contact'); exit;
}
if ($email !== '' && !filter_var($email, FILTER_VALIDATE_EMAIL)) { $email = ''; }
if ($email === '' && $phone === '') { header('Location: ' . $back . '?error=1#contact'); exit; }

$to      = 'contact@manishworks.com';
$subject = 'New enquiry: ' . ($service !== '' ? $service : 'General') . ' — ' . preg_replace('/[^\p{L}\p{N} .\-]/u', '', $name);
$body    = "Name: $name\nEmail: $email\nPhone/WhatsApp: $phone\nCompany/website: $company\nService: $service\nBudget: $budget\nPage: $back\nIP: $ip\n\n$message\n";
$headers  = "From: manishworks.com <contact@manishworks.com>\r\n";
if ($email !== '') { $headers .= "Reply-To: $email\r\n"; }
$headers .= "MIME-Version: 1.0\r\n";
$headers .= "Content-Type: text/plain; charset=UTF-8\r\n";
$headers .= "Content-Transfer-Encoding: base64\r\n";

@mail($to, '=?UTF-8?B?' . base64_encode($subject) . '?=', chunk_split(base64_encode($body)), $headers);
header('Location: ' . $back . '?sent=1#contact');
exit;
