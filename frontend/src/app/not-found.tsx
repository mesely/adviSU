import { Redirect } from "@/components/layout/guards";

/** Unknown addresses go home, as they always have. */
export default function NotFound() {
  return <Redirect to="/" />;
}
