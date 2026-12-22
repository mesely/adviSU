import { Redirect } from "@/components/layout/guards";

/** Old sign-up address: there is one "continue" screen now. */
export default function Page() {
  return <Redirect to="/login" />;
}
