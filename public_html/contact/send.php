<?php
// Enquiry handler for manishworks.com. Sends form submissions to contact@manishworks.com.
header('X-Robots-Tag: noindex');
if ($_SERVER['REQUEST_METHOD'] !== 'POST') { header('Location: /contact/'); exit; }

function field($k, $max = 2000) {
  $v = isset($_POST[$k]) ? trim((string)$_POST[$k]) : '';
  $v = str_replace(["\r", "\0"], '', $v);
  return mb_substr($v, 0, $max);
}

$back = field('source', 200);
if (!preg_match('#^/[a-z0-9\-/]*$#', $back)) { $back = '/contact/'; }

// Spam checks: honeypot field must be empty, and the form must take at least 3 seconds to fill.
$ts = (int) field('ts', 20);
if (field('website') !== '' || ($ts > 0 && time() - $ts < 3)) { header('Location: ' . $back . '?sent=1#contact'); exit; }

$name    = field('name', 120);
$email   = field('email', 160);
$phone   = field('phone', 40);
$company = field('company', 160);
$service = field('service', 120);
$budget  = field('budget', 60);
$message = field('message', 4000);

if ($name === '' || ($email === '' && $phone === '') || $message === '') {
  header('Location: ' . $back . '?error=1#contact'); exit;
}
if ($email !== '' && !filter_var($email, FILTER_VALIDATE_EMAIL)) { $email = ''; }

$to      = 'contact@manishworks.com';
$subject = 'New enquiry: ' . ($service !== '' ? $service : 'General') . ' — ' . preg_replace('/[^\p{L}\p{N} .\-]/u', '', $name);
$body    = "Name: $name\nEmail: $email\nPhone/WhatsApp: $phone\nCompany/website: $company\nService: $service\nBudget: $budget\nPage: $back\n\n$message\n";
$headers = "From: manishworks.com <contact@manishworks.com>\r\n";
if ($email !== '') { $headers .= "Reply-To: $email\r\n"; }
$headers .= "Content-Type: text/plain; charset=UTF-8\r\n";

@mail($to, '=?UTF-8?B?' . base64_encode($subject) . '?=', $body, $headers);
header('Location: ' . $back . '?sent=1#contact');
exit;
