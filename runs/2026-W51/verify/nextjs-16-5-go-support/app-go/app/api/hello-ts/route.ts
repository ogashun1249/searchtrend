export async function GET(request: Request) {
  const name = new URL(request.url).searchParams.get('name') ?? ''
  return Response.json({ message: 'Hello from TypeScript!', node: process.version, name })
}

export async function POST(request: Request) {
  const body = await request.json().catch(() => null)
  if (!body) return new Response('Invalid request body', { status: 400 })
  return Response.json({ hello: body.name }, { status: 201 })
}
