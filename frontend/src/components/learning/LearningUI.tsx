import { Field, inputClass } from "../common/TrainingUI";
import type { Language } from "../../types";

export function languageText(
  language: Language,
  english: string,
  urdu: string,
) {
  return language === "ur" ? urdu : english;
}
export function LanguagePicker({
  value,
  onChange,
}: {
  value: Language;
  onChange: (language: Language) => void;
}) {
  return (
    <Field label="Language / Zaban">
      <select
        className={inputClass}
        value={value}
        onChange={(e) => onChange(e.target.value as Language)}
      >
        <option value="en">English</option>
        <option value="ur">Roman Urdu</option>
      </select>
    </Field>
  );
}
export function SafetyNotice({ language }: { language: Language }) {
  return (
    <div className="border border-teal-400/20 bg-teal-400/5 rounded-xl p-5 text-sm text-slate-300 space-y-2">
      <p>
        {languageText(
          language,
          "This is voluntary, fictional security-awareness training. Nothing is sent outside this app. Never enter real passwords, codes, payment details, or personal information.",
          "Yeh razakarana, farzi security training hai. Is app se bahar koi paigham nahin bheja jata. Asal password, code, adaigi ya zaati maloomat kabhi darj na karein.",
        )}
      </p>
      <p>
        {languageText(
          language,
          "Your organization can see your consent decisions, recorded actions, and educational results. You can refuse or withdraw consent. Stop is always available; a stopped assessment cannot be restarted and is not scored as completed.",
          "Aap ki organization aap ki razamandi, record shuda amal aur taleemi nataij dekh sakti hai. Aap inkar ya razamandi wapas le sakte hain. Rokne ka button hamesha mojood hai; ruki hui mashq dobara shuru nahin hoti aur mukammal score nahin leti.",
        )}
      </p>
      <p>
        {languageText(
          language,
          "Each assessment lasts up to ten minutes. Classification is final for each message. The rubric is 50% correct classification and 50% required verification; speed is not scored. This is not a psychological or employee-risk assessment.",
          "Har mashq ki had das minute hai. Har paigham ka aakhri faisla tabdeel nahin hota. Score ka 50% sahi pehchan aur 50% zaroori tasdeeq hai; raftaar ka score nahin. Yeh nafsiyati ya mulazim ke khatre ka jaiza nahin hai.",
        )}
      </p>
    </div>
  );
}
export const actionLabels = {
  en: {
    inspect: "Inspect sender",
    attachment: "Inspect safe preview",
    reply: "Ask for clarification (scripted)",
    verify: "Check trusted directory",
    report: "Report suspicious",
    legitimate: "Mark legitimate",
  },
  ur: {
    inspect: "Bhejne wale ki tafseel",
    attachment: "Mehfooz preview dekhein",
    reply: "Wazahat poochhein (tayyar jawab)",
    verify: "Bharosemand directory se tasdeeq",
    report: "Mashkook report karein",
    legitimate: "Durust qarar dein",
  },
};
export type TrainingAction = keyof typeof actionLabels.en;
