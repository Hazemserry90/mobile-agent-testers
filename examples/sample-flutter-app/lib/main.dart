import 'package:flutter/material.dart';
import 'package:flutter_localizations/flutter_localizations.dart';

void main() => runApp(const PanelChatApp());

class _Strings {
  final String welcome;
  final String consent;
  final String continueLabel;
  final String messagesTitle;
  final String quickReply;
  final String dialogTitle;
  final String dialogBody;
  final String cancel;
  final String sendMessage;
  final String replyHint;
  final String sendTooltip;
  final String settingsTitle;
  final String backTooltip;
  final String notificationPreferences;
  final String upgradeToPro;
  final String proPlanDetails;
  final String promoHint;
  final String applyPromo;
  final String promoInvalid;
  final String promoApplied;
  final String payNow;

  const _Strings({
    required this.welcome,
    required this.consent,
    required this.continueLabel,
    required this.messagesTitle,
    required this.quickReply,
    required this.dialogTitle,
    required this.dialogBody,
    required this.cancel,
    required this.sendMessage,
    required this.replyHint,
    required this.sendTooltip,
    required this.settingsTitle,
    required this.backTooltip,
    required this.notificationPreferences,
    required this.upgradeToPro,
    required this.proPlanDetails,
    required this.promoHint,
    required this.applyPromo,
    required this.promoInvalid,
    required this.promoApplied,
    required this.payNow,
  });

  static _Strings of(BuildContext context) {
    final code = Localizations.localeOf(context).languageCode;
    return _byLang[code] ?? _byLang['en']!;
  }

  static const Map<String, _Strings> _byLang = {
    'en': _Strings(
      welcome: 'Welcome to PanelChat',
      consent: 'By continuing you accept the Privacy Policy and Terms of Use.',
      continueLabel: 'Continue',
      messagesTitle: 'Messages',
      quickReply: 'Quick Reply',
      dialogTitle: 'Quick Reply — Confirm Message',
      dialogBody: 'Confirm sending your message to the team channel now?',
      cancel: 'Cancel',
      sendMessage: 'Send Message',
      replyHint: 'Type a reply...',
      sendTooltip: 'Send reply',
      settingsTitle: 'Settings',
      backTooltip: 'Back',
      notificationPreferences: 'Notification Preferences',
      upgradeToPro: 'Upgrade to Pro',
      proPlanDetails: 'Pro Plan — \$9.99 / month',
      promoHint: 'Promo code (optional)',
      applyPromo: 'Apply Promo Code',
      promoInvalid: 'Enter a valid promo code or continue directly to payment.',
      promoApplied: 'Promo code applied: 20% discount active.',
      payNow: 'Pay Now',
    ),
    'sv': _Strings(
      welcome: 'Välkommen till PanelChat',
      consent: 'Genom att fortsätta godkänner du integritetspolicyn och användarvillkoren.',
      continueLabel: 'Fortsätt',
      messagesTitle: 'Meddelanden',
      quickReply: 'Snabbsvar',
      dialogTitle: 'Snabbsvar — Bekräfta meddelande',
      dialogBody: 'Vill du skicka detta direktmeddelande till hela arbetsgruppen omedelbart?',
      cancel: 'Avbryt',
      sendMessage: 'Skicka meddelande',
      replyHint: 'Skriv ett svar...',
      sendTooltip: 'Skicka svar',
      settingsTitle: 'Inställningar',
      backTooltip: 'Tillbaka',
      notificationPreferences: 'Aviseringsinställningar',
      upgradeToPro: 'Uppgradera till Pro',
      proPlanDetails: 'Pro-plan — 99 kr / månad',
      promoHint: 'Rabattkod (valfritt)',
      applyPromo: 'Använd rabattkod',
      promoInvalid: 'Ange en giltig rabattkod eller fortsätt direkt till betalning.',
      promoApplied: 'Rabattkod tillagd: 20% rabatt aktiverad.',
      payNow: 'Betala nu',
    ),
    'de': _Strings(
      welcome: 'Willkommen bei PanelChat',
      consent: 'Durch Fortfahren akzeptieren Sie die Datenschutzbestimmungen und Nutzungsbedingungen.',
      continueLabel: 'Weiter',
      messagesTitle: 'Nachrichten',
      quickReply: 'Schnellantwort',
      dialogTitle: 'Schnellantwort — Bestätigung',
      dialogBody: 'Möchten Sie diese Textnachricht sofort an alle Gruppenteilnehmer übermitteln?',
      cancel: 'Abbrechen',
      sendMessage: 'Nachricht senden',
      replyHint: 'Antwort schreiben...',
      sendTooltip: 'Antwort senden',
      settingsTitle: 'Einstellungen',
      backTooltip: 'Zurück',
      notificationPreferences: 'Benachrichtigungseinstellungen',
      upgradeToPro: 'Auf Pro aktualisieren',
      proPlanDetails: 'Pro-Tarif — 9,99 € / Monat',
      promoHint: 'Gutscheincode (optional)',
      applyPromo: 'Gutscheincode einlösen',
      promoInvalid: 'Gültigen Gutscheincode eingeben oder direkt bezahlen.',
      promoApplied: 'Gutscheincode aktiviert: 20% Rabatt.',
      payNow: 'Jetzt bezahlen',
    ),
    'fi': _Strings(
      welcome: 'Tervetuloa PanelChatiin',
      consent: 'Jatkamalla hyväksyt tietosuojakäytännön sekä käyttöehdot.',
      continueLabel: 'Jatka',
      messagesTitle: 'Viestit',
      quickReply: 'Pikavastaus',
      dialogTitle: 'Pikavastaus — Vahvista viesti',
      dialogBody: 'Haluatko lähettää tämän tekstiviestin kaikille ryhmän jäsenille välittömästi?',
      cancel: 'Peruuta',
      sendMessage: 'Lähetä viesti',
      replyHint: 'Kirjoita vastaus...',
      sendTooltip: 'Lähetä vastaus',
      settingsTitle: 'Asetukset',
      backTooltip: 'Takaisin',
      notificationPreferences: 'Ilmoitusasetukset',
      upgradeToPro: 'Päivitä Pro-versioon',
      proPlanDetails: 'Pro-tilaus — 9,99 € / kk',
      promoHint: 'Alennuskoodi (valinnainen)',
      applyPromo: 'Käytä alennuskoodi',
      promoInvalid: 'Syötä kelvollinen alennuskoodi tai jatka maksuun.',
      promoApplied: 'Alennuskoodi käytössä: 20% alennus.',
      payNow: 'Maksa nyt',
    ),
    'ar': _Strings(
      welcome: 'مرحباً بك في PanelChat',
      consent: 'بالمتابعة فإنك توافق على سياسة الخصوصية وشروط الاستخدام.',
      continueLabel: 'متابعة',
      messagesTitle: 'الرسائل',
      quickReply: 'رد سريع',
      dialogTitle: 'تأكيد إرسال الرسالة',
      dialogBody: 'هل تريد إرسال هذه الرسالة النصية إلى قناة الفريق الآن؟',
      cancel: 'إلغاء',
      sendMessage: 'إرسال الرسالة',
      replyHint: 'اكتب رداً...',
      sendTooltip: 'إرسال الرد',
      settingsTitle: 'الإعدادات',
      backTooltip: 'رجوع',
      notificationPreferences: 'تفضيلات الإشعارات',
      upgradeToPro: 'الترقية إلى Pro',
      proPlanDetails: 'خطة Pro — 9.99\$ شهرياً',
      promoHint: 'رمز الخصم (اختياري)',
      applyPromo: 'تطبيق الرمز',
      promoInvalid: 'أدخل رمز خصم صالحاً أو تابع الدفع مباشرة.',
      promoApplied: 'تم تطبيق رمز الخصم بنجاح (خصم 20%).',
      payNow: 'ادفع الآن',
    ),
    'he': _Strings(
      welcome: 'ברוך הבא ל-PanelChat',
      consent: 'בהמשך השימוש הנך מאשר את מדיניות הפרטיות ותנאי השימוש.',
      continueLabel: 'המשך',
      messagesTitle: 'הודעות',
      quickReply: 'תגובה מהירה',
      dialogTitle: 'אישור שליחת הודעה',
      dialogBody: 'האם לשלוח הודעה זו לערוץ הצוות כעת?',
      cancel: 'ביטול',
      sendMessage: 'שלח הודעה',
      replyHint: 'הקלד תגובה...',
      sendTooltip: 'שלח תגובה',
      settingsTitle: 'הגדרות',
      backTooltip: 'חזור',
      notificationPreferences: 'העדפות התראות',
      upgradeToPro: 'שדרג ל-Pro',
      proPlanDetails: 'חבילת Pro — \$9.99 לחודש',
      promoHint: 'קוד קופון (אופציונלי)',
      applyPromo: 'החל קוד קופון',
      promoInvalid: 'הזן קוד קופון תקין או המשך ישירות לתשלום.',
      promoApplied: 'קוד הקופון הוחל: 20% הנחה.',
      payNow: 'שלם עכשיו',
    ),
    'fr': _Strings(
      welcome: 'Bienvenue sur PanelChat',
      consent: 'En continuant, vous acceptez la politique de confidentialité et les conditions.',
      continueLabel: 'Continuer',
      messagesTitle: 'Messages',
      quickReply: 'Réponse rapide',
      dialogTitle: 'Confirmer le message',
      dialogBody: 'Voulez-vous envoyer ce message à toute l’équipe maintenant ?',
      cancel: 'Annuler',
      sendMessage: 'Envoyer',
      replyHint: 'Écrire une réponse...',
      sendTooltip: 'Envoyer la réponse',
      settingsTitle: 'Paramètres',
      backTooltip: 'Retour',
      notificationPreferences: 'Préférences de notification',
      upgradeToPro: 'Passer à Pro',
      proPlanDetails: 'Forfait Pro — 9,99 € / mois',
      promoHint: 'Code promo (facultatif)',
      applyPromo: 'Appliquer le code',
      promoInvalid: 'Saisissez un code valide ou poursuivez le paiement.',
      promoApplied: 'Code promo appliqué : -20%.',
      payNow: 'Payer maintenant',
    ),
    'es': _Strings(
      welcome: 'Bienvenido a PanelChat',
      consent: 'Al continuar aceptas la Política de Privacidad y los Términos de Uso.',
      continueLabel: 'Continuar',
      messagesTitle: 'Mensajes',
      quickReply: 'Respuesta rápida',
      dialogTitle: 'Confirmar mensaje',
      dialogBody: '¿Deseas enviar este mensaje al canal del equipo ahora?',
      cancel: 'Cancelar',
      sendMessage: 'Enviar mensaje',
      replyHint: 'Escribe una respuesta...',
      sendTooltip: 'Enviar respuesta',
      settingsTitle: 'Ajustes',
      backTooltip: 'Atrás',
      notificationPreferences: 'Preferencias de notificaciones',
      upgradeToPro: 'Actualizar a Pro',
      proPlanDetails: 'Plan Pro — 9,99 € / mes',
      promoHint: 'Código promocional (opcional)',
      applyPromo: 'Aplicar código',
      promoInvalid: 'Introduce un código válido o continúa al pago.',
      promoApplied: 'Código aplicado: 20% de descuento.',
      payNow: 'Pagar ahora',
    ),
    'ja': _Strings(
      welcome: 'PanelChatへようこそ',
      consent: '続行することでプライバシーポリシーと利用規約に同意したものとみなされます。',
      continueLabel: '続ける',
      messagesTitle: 'メッセージ',
      quickReply: 'クイック返信',
      dialogTitle: 'メッセージ送信の確認',
      dialogBody: 'このメッセージをチームチャンネルへ今すぐ送信しますか？',
      cancel: 'キャンセル',
      sendMessage: '送信する',
      replyHint: '返信を入力...',
      sendTooltip: '返信を送信',
      settingsTitle: '設定',
      backTooltip: '戻る',
      notificationPreferences: '通知設定',
      upgradeToPro: 'Proにアップグレード',
      proPlanDetails: 'Proプラン — 月額 \$9.99',
      promoHint: 'プロモコード（任意）',
      applyPromo: 'コードを適用',
      promoInvalid: '有効なコードを入力するか、そのままお支払いへ進んでください。',
      promoApplied: '20%割引コードが適用されました。',
      payNow: '今すぐ支払う',
    ),
    'pt': _Strings(
      welcome: 'Bem-vindo ao PanelChat',
      consent: 'Ao continuar, você concorda com a Política de Privacidade e os Termos de Uso.',
      continueLabel: 'Continuar',
      messagesTitle: 'Mensagens',
      quickReply: 'Resposta rápida',
      dialogTitle: 'Confirmar mensagem',
      dialogBody: 'Deseja enviar esta mensagem para o canal da equipe agora?',
      cancel: 'Cancelar',
      sendMessage: 'Enviar mensagem',
      replyHint: 'Digite uma resposta...',
      sendTooltip: 'Enviar resposta',
      settingsTitle: 'Configurações',
      backTooltip: 'Voltar',
      notificationPreferences: 'Preferências de notificação',
      upgradeToPro: 'Atualizar para Pro',
      proPlanDetails: 'Plano Pro — R\$ 49,90 / mês',
      promoHint: 'Código promocional (opcional)',
      applyPromo: 'Aplicar código',
      promoInvalid: 'Digite um código válido ou siga direto para o pagamento.',
      promoApplied: 'Código aplicado: 20% de desconto.',
      payNow: 'Pagar agora',
    ),
  };
}

class PanelChatApp extends StatelessWidget {
  const PanelChatApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'PanelChat',
      debugShowCheckedModeBanner: false,
      theme: ThemeData.dark(useMaterial3: true),
      localizationsDelegates: const [
        GlobalMaterialLocalizations.delegate,
        GlobalWidgetsLocalizations.delegate,
        GlobalCupertinoLocalizations.delegate,
      ],
      supportedLocales: const [
        Locale('en', 'US'),
        Locale('sv', 'SE'),
        Locale('de', 'DE'),
        Locale('fi', 'FI'),
        Locale('ar', 'SA'),
        Locale('he', 'IL'),
        Locale('fr', 'FR'),
        Locale('es', 'ES'),
        Locale('ja', 'JP'),
        Locale('pt', 'BR'),
      ],
      home: const OnboardingScreen(),
    );
  }
}

class OnboardingScreen extends StatelessWidget {
  const OnboardingScreen({super.key});

  @override
  Widget build(BuildContext context) {
    final s = _Strings.of(context);
    return Scaffold(
      appBar: AppBar(title: const Text('PanelChat')),
      body: SafeArea(
        child: SingleChildScrollView(
          padding: const EdgeInsets.all(20),
          child: Center(
            child: ConstrainedBox(
              constraints: const BoxConstraints(maxWidth: 560),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [
                  Text(s.welcome, style: Theme.of(context).textTheme.headlineMedium),
                  const SizedBox(height: 16),
                  // FIX BUG-007: Allow full multi-line wrapping for German/Swedish/Finnish copy
                  Text(s.consent, softWrap: true),
                  const SizedBox(height: 32),
                  // FIX BUG-005: Flexible minHeight >= 48dp CTA that scales cleanly with large fonts
                  ConstrainedBox(
                    constraints: const BoxConstraints(minHeight: 48),
                    child: FilledButton(
                      style: FilledButton.styleFrom(
                        minimumSize: const Size.fromHeight(48),
                        padding: const EdgeInsets.symmetric(horizontal: 20, vertical: 14),
                      ),
                      onPressed: () => Navigator.push(
                        context,
                        MaterialPageRoute(builder: (_) => const MessagesScreen()),
                      ),
                      child: Text(s.continueLabel, textAlign: TextAlign.center),
                    ),
                  ),
                ],
              ),
            ),
          ),
        ),
      ),
    );
  }
}

class MessagesScreen extends StatefulWidget {
  const MessagesScreen({super.key});

  @override
  State<MessagesScreen> createState() => _MessagesScreenState();
}

class _MessagesScreenState extends State<MessagesScreen> {
  final TextEditingController _replyController = TextEditingController();

  @override
  void dispose() {
    _replyController.dispose();
    super.dispose();
  }

  void _showQuickReplyDialog(BuildContext context) {
    final s = _Strings.of(context);
    showDialog<void>(
      context: context,
      builder: (_) => AlertDialog(
        title: Text(s.dialogTitle, softWrap: true),
        // FIX BUG-002: Scrollable, wrapping dialog content prevents horizontal overflow on all locales
        content: SingleChildScrollView(
          child: Text(s.dialogBody, softWrap: true),
        ),
        actionsOverflowDirection: VerticalDirection.down,
        actionsOverflowButtonSpacing: 8,
        actions: [
          TextButton(onPressed: () => Navigator.pop(context), child: Text(s.cancel)),
          FilledButton(onPressed: () => Navigator.pop(context), child: Text(s.sendMessage)),
        ],
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    final s = _Strings.of(context);
    return Scaffold(
      appBar: AppBar(
        title: Text(s.messagesTitle),
        actions: [
          IconButton(
            tooltip: s.settingsTitle,
            icon: const Icon(Icons.settings),
            onPressed: () => Navigator.push(
              context,
              MaterialPageRoute(builder: (_) => const SettingsScreen()),
            ),
          ),
        ],
      ),
      body: SafeArea(
        child: Column(
          children: [
            Expanded(
              child: Center(
                child: FilledButton(
                  onPressed: () => _showQuickReplyDialog(context),
                  child: Text(s.quickReply),
                ),
              ),
            ),
            // FIX BUG-003: Directional Row + Expanded TextField prevents RTL send-icon overlap
            Padding(
              padding: const EdgeInsetsDirectional.fromSTEB(16, 8, 16, 16),
              child: Row(
                children: [
                  Expanded(
                    child: TextField(
                      controller: _replyController,
                      decoration: InputDecoration(
                        hintText: s.replyHint,
                        border: const OutlineInputBorder(),
                      ),
                    ),
                  ),
                  const SizedBox(width: 8),
                  IconButton.filled(
                    tooltip: s.sendTooltip,
                    constraints: const BoxConstraints(minWidth: 48, minHeight: 48),
                    icon: const Icon(Icons.send),
                    onPressed: () => _replyController.clear(),
                  ),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }
}

class SettingsScreen extends StatelessWidget {
  const SettingsScreen({super.key});

  @override
  Widget build(BuildContext context) {
    final s = _Strings.of(context);
    return Scaffold(
      appBar: AppBar(
        // FIX BUG-004: Accessible >=48x48dp back button with explicit semantic tooltip
        leading: IconButton(
          tooltip: s.backTooltip,
          constraints: const BoxConstraints(minWidth: 48, minHeight: 48),
          icon: const Icon(Icons.arrow_back),
          onPressed: () => Navigator.pop(context),
        ),
        title: Text(s.settingsTitle),
      ),
      body: Center(
        child: ConstrainedBox(
          constraints: const BoxConstraints(maxWidth: 560),
          child: ListView(
            padding: const EdgeInsets.all(16),
            children: [
              // FIX BUG-006: Fully localized Notification Preferences label
              ListTile(title: Text(s.notificationPreferences)),
              const SizedBox(height: 12),
              FilledButton(
                style: FilledButton.styleFrom(minimumSize: const Size.fromHeight(48)),
                onPressed: () => Navigator.push(
                  context,
                  MaterialPageRoute(builder: (_) => const CheckoutScreen()),
                ),
                child: Text(s.upgradeToPro),
              ),
            ],
          ),
        ),
      ),
    );
  }
}

class CheckoutScreen extends StatefulWidget {
  const CheckoutScreen({super.key});

  @override
  State<CheckoutScreen> createState() => _CheckoutScreenState();
}

class _CheckoutScreenState extends State<CheckoutScreen> {
  final TextEditingController _promoController = TextEditingController();
  String? _promoFeedback;
  bool _promoSuccess = false;

  @override
  void dispose() {
    _promoController.dispose();
    super.dispose();
  }

  void _applyPromo(_Strings s) {
    final code = _promoController.text.trim().toUpperCase();
    setState(() {
      // FIX BUG-001: Validate promo code gracefully and never disable 'Pay Now'
      if (code == 'SAVE20') {
        _promoSuccess = true;
        _promoFeedback = s.promoApplied;
      } else {
        _promoSuccess = false;
        _promoFeedback = s.promoInvalid;
      }
    });
  }

  @override
  Widget build(BuildContext context) {
    final s = _Strings.of(context);
    return Scaffold(
      appBar: AppBar(title: Text(s.upgradeToPro)),
      body: SafeArea(
        child: SingleChildScrollView(
          padding: const EdgeInsets.all(20),
          // FIX BUG-008: Responsive max-width container prevents full-width card stretching on tablets
          child: Center(
            child: ConstrainedBox(
              constraints: const BoxConstraints(maxWidth: 560),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [
                  Card(
                    child: Padding(
                      padding: const EdgeInsets.all(16),
                      child: Text(s.proPlanDetails, style: Theme.of(context).textTheme.titleMedium),
                    ),
                  ),
                  const SizedBox(height: 16),
                  TextField(
                    controller: _promoController,
                    decoration: InputDecoration(
                      labelText: s.promoHint,
                      border: const OutlineInputBorder(),
                      helperText: _promoFeedback,
                      helperStyle: TextStyle(
                        color: _promoSuccess ? Colors.greenAccent : Colors.amberAccent,
                      ),
                    ),
                  ),
                  const SizedBox(height: 12),
                  OutlinedButton(
                    style: OutlinedButton.styleFrom(minimumSize: const Size.fromHeight(48)),
                    onPressed: () => _applyPromo(s),
                    child: Text(s.applyPromo),
                  ),
                  const SizedBox(height: 12),
                  FilledButton(
                    style: FilledButton.styleFrom(minimumSize: const Size.fromHeight(48)),
                    onPressed: () {
                      ScaffoldMessenger.of(context).showSnackBar(
                        SnackBar(content: Text(s.payNow)),
                      );
                    },
                    child: Text(s.payNow),
                  ),
                ],
              ),
            ),
          ),
        ),
      ),
    );
  }
}
