import { Suspense } from "react";
import { Spinner } from "@/components/ui";
import { ProjectDetailView } from "./ProjectDetailView";

async function Detail({ params }: Pick<PageProps<"/projects/[id]">, "params">) {
  const { id } = await params;
  return <ProjectDetailView id={id} />;
}

export default function ProjectPage({ params }: PageProps<"/projects/[id]">) {
  return (
    <Suspense fallback={<Spinner />}>
      <Detail params={params} />
    </Suspense>
  );
}
