import { useTranslation } from "react-i18next";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "~/components/ui/select"; // Import shadcn/ui Select components
import languageCodes from "../../lib/language_codes.json"; // Import language codes

// Define language configuration by mapping over the imported JSON
const languages = Object.entries(languageCodes).map(([code, name]) => ({ code, name }));


export function LanguageSwitcher() {
  const { i18n } = useTranslation();

  const currentLanguage = languages.find(lang => i18n.language?.startsWith(lang.code)) || languages[0];

  const switchLanguage = (langCode: string) => {
    i18n.changeLanguage(langCode);
  };

  return (
    <div className="fixed top-6 left-6 z-[10002]">
      <Select value={currentLanguage.code} onValueChange={switchLanguage}>
        <SelectTrigger
          className="h-11 px-4 rounded-full bg-white/40 dark:bg-white/10 backdrop-blur-2xl border border-white/50 dark:border-white/20 shadow-lg shadow-black/5 transition-all duration-150 cursor-pointer focus:ring-2 focus:ring-primary focus:ring-offset-2 hover:bg-white/60 dark:hover:bg-white/20 hover:shadow-xl active:scale-95"
          aria-label="Change language"
        >
          <SelectValue placeholder={currentLanguage.name} />
        </SelectTrigger>
        <SelectContent className="bg-white/70 dark:bg-neutral-900/70 backdrop-blur-2xl border border-white/50 dark:border-white/20 rounded-2xl shadow-xl">
          {languages.map((lang) => (
            <SelectItem
              key={lang.code}
              value={lang.code}
              className="cursor-pointer rounded-xl"
            >
              {lang.name}
            </SelectItem>
          ))}
        </SelectContent>
      </Select>
    </div>
  );
}