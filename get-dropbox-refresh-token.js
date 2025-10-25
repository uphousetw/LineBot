// Node >=18
import express from 'express';
import crypto from 'crypto';
import open from 'open';

const PORT = 53682; // 要與 Dropbox Redirect URI 一致
const REDIRECT_URI = `http://localhost:${PORT}/finish`;
const APP_KEY = process.env.DROPBOX_APP_KEY || 'd5yticb55qxdkz2';

// --- 產生 PKCE 參數 ---
function base64url(buf) {
  return buf.toString('base64').replace(/\+/g,'-').replace(/\//g,'_').replace(/=+$/,'');
}
function genPkce() {
  const verifier = base64url(crypto.randomBytes(32));
  const challenge = base64url(crypto.createHash('sha256').update(verifier).digest());
  return { verifier, challenge };
}

async function main() {
  if (!APP_KEY || APP_KEY === 'PUT_YOUR_APP_KEY_HERE') {
    console.error('請設定環境變數 DROPBOX_APP_KEY，或在程式中替換 APP_KEY');
    process.exit(1);
  }

  const { verifier, challenge } = genPkce();
  const app = express();

  const server = app.listen(PORT, () => console.log(`Listening on ${REDIRECT_URI}`));

  // Dropbox 會把 code 丟到這裡
  app.get('/finish', async (req, res) => {
    const code = req.query.code;
    if (!code) {
      res.status(400).send('Missing code'); return;
    }

    try {
      const body = new URLSearchParams({
        grant_type: 'authorization_code',
        code: code,
        client_id: APP_KEY,
        redirect_uri: REDIRECT_URI,
        code_verifier: verifier
      });

      const tokenRes = await fetch('https://api.dropboxapi.com/oauth2/token', {
        method: 'POST',
        headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
        body
      });

      const json = await tokenRes.json();
      if (!tokenRes.ok) {
        console.error('Token error:', json);
        res.status(500).send('Token exchange failed，詳見終端機'); 
      } else {
        console.log('\n=== Dropbox OAuth 結果 ===');
        console.log('access_token (短期)：', json.access_token);
        console.log('token_type：', json.token_type);
        console.log('expires_in(秒)：', json.expires_in);
        console.log('scope：', json.scope);
        console.log('uid：', json.uid);
        console.log('account_id：', json.account_id);
        console.log('\n*** refresh_token（請複製到 GAS Script Properties → DROPBOX_REFRESH_TOKEN）***\n');
        console.log(json.refresh_token, '\n');

        res.send('取得成功！請回終端機複製 refresh_token。這個視窗可以關閉。');
      }
    } catch (e) {
      console.error(e);
      res.status(500).send('Unexpected error');
    } finally {
      setTimeout(() => server.close(), 800);
    }
  });

  // 開啟授權頁
  const authUrl = new URL('https://www.dropbox.com/oauth2/authorize');
  authUrl.searchParams.set('client_id', APP_KEY);
  authUrl.searchParams.set('response_type', 'code');
  authUrl.searchParams.set('redirect_uri', REDIRECT_URI);
  authUrl.searchParams.set('token_access_type', 'offline'); // 必須，才會給 refresh_token
  authUrl.searchParams.set('code_challenge', challenge);
  authUrl.searchParams.set('code_challenge_method', 'S256');

  console.log('\n打開瀏覽器進行 Dropbox 授權…');
  console.log(authUrl.toString(), '\n');
  await open(authUrl.toString());
}

main().catch(e => { console.error(e); process.exit(1); });
