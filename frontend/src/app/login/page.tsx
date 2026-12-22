import { RedirectIfAuthed } from "@/components/layout/guards";
import LoginPage from "@/screens/LoginPage";

export default function Page() {
  return (
    <RedirectIfAuthed>
      <LoginPage />
    </RedirectIfAuthed>
  );
}
