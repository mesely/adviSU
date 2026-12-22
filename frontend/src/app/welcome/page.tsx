import { RedirectIfAuthed } from "@/components/layout/guards";
import LandingPage from "@/screens/LandingPage";

export default function Page() {
  return (
    <RedirectIfAuthed prerender>
      <LandingPage />
    </RedirectIfAuthed>
  );
}
